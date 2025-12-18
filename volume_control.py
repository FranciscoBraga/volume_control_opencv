import cv2
import numpy as np
import mediapipe  as mp
import math 
import time

import pulsectl

from projeto_hand_tracking import Detector


capture = cv2.VideoCapture(0)

capture.set(cv2.CAP_PROP_FOURCC,cv2.VideoWriter_fourcc('M','J','P','G'))
cam_width = 1920
cam_height = 1080
capture.set(cv2.CAP_PROP_FRAME_WIDTH,cam_width)
capture.set(cv2.CAP_PROP_FRAME_HEIGHT, cam_height)

hand_detector = Detector()

def set_linux_volume(volume_percent):
    """
    Função para definir volume no Linux.
    volume_percent: float entre 0.0 e 1.0
    """
    with pulsectl.Pulse('volume-control') as pulse:
        # Pega a saída de áudio padrão (o alto-falante principal)
        sink = pulse.server_info().default_sink_name
        # print(sink)
        target_sink = pulse.get_sink_by_name(sink)
        # print(target_sink)
        
        # Define o volume
        pulse.volume_set_all_chans(target_sink, volume_percent)

vol = 0
vol_bar = 400
 
while True:
    _, img = capture.read()

    img = hand_detector.find_hands(img)
    landmark_list=hand_detector.find_position(img)

    if landmark_list:
        x1,y1= landmark_list[4][1], landmark_list[4][2]
        x2,y2= landmark_list[8][1], landmark_list[8][2]

        center_x= (x1+x2)  //2
        center_y = (y1+y2) //2

        img = hand_detector.draw_in_position(img,[x1,x2,center_x],[y1,y2,center_y])
        cv2.putText(img,f"{vol}%",(x2,y2),cv2.FONT_HERSHEY_DUPLEX,1,(30,186,35),3)
        cv2.line(img,(x1,y1),(x2,y2),(30,186,35),3)

        length = math.hypot(x2-x1,y2-y1)

        hand_range =[80,325]

        vol = (length-hand_range[0])/hand_range[1]
        if vol > 1 : vol = 1
        if vol < 0: vol = 0
        
        vol_bar = np.interp(length,hand_range,[400,150])
        vol_percentage = np.interp(length, hand_range,[0,100])

        set_linux_volume(vol)
    
    #Desenhar a barra do volume
    cv2.rectangle(img,(50,150),(85,400),(30,30,186),3)

    #Completar o interior da barra de volume
    cv2.rectangle(img,(50,int(vol_bar)),(85,400),(30,186,35),cv2.FILLED) 


    cv2.imshow('Video',img)
    
    if cv2.waitKey(20) & 0XFF == ord('q'):
        break