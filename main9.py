
import cv2
import time
import array
from sound2 import song_foundmp3_3, song_notfoundmp3_3, song_sleepmp3_3, song_foundwarcraft, song_sleepwarcraft,song_tiredwarcraft,song_notfoundwarcraft
from analis_eye_close import analis_eye_main, detect_yawn



"""
def count_seconds(count_triggers, variable, time1):

    second_start=time.time()
    if variable == 'rot open':
        if time1-second_start>
    return array
"""


def analis_face(rezhim):
    cap = cv2.VideoCapture(0)
    flag=1
    flag2=1

    second_start=time.time()
    second_res=0
    flag3=1
    second_start2=time.time()
    second_res2=0

    second_start3=time.time()
    second_res3=0

    text="loading sleep"
    text2_naklon="loading naklon"
    text3="loading rot"

    pitch_naklon_z=0
    start_time=None
    yawn_detected=0
    mouth_openness=0
    #пробую добавить флаг который будет добавлять счетчик
    flag_open_rot=0
    flag_close_eye=0
    flag_naklon_head=0
    flag_naklon_head2=0
    count_triggers=[0,0,0] #моргание, наклон, открытие рта макс 3

    while True:

        second_end=time.time()
        _, image = cap.read()
        #анализ глаз и наклона головы
        EAR, proverka,pitch_naklon_z, image=analis_eye_main(image)
        #анализ открыт рот
        yawn_detected, mouth_openness=detect_yawn(image)
        mouth_openness=round(mouth_openness)


        if proverka==0:
            if rezhim=='2':
                song_notfoundwarcraft()
            elif rezhim!='2':
                song_notfoundmp3_3()
            flag=1
        if proverka==1 and flag==1:
            if rezhim=='2':
                song_foundwarcraft()
            elif rezhim!='2':
                song_foundmp3_3()
            flag=0

        if EAR<0.2 and proverka==1:
            if flag2==1:
                second_start=time.time()
                flag2=0
            second_res=second_end-second_start
            #print("second_res = ",second_res)

            if (second_res>=1 ):#если глаз закрыт 1 секунды
                text = "status driver - sleep > 1 second"
                if rezhim=='2':
                    song_sleepwarcraft()
                else:
                    song_sleepmp3_3()
                flag_close_eye=1

            else:
                text="status driver - drive"
                if flag_close_eye==1:
                    count_triggers[0]=count_triggers[0]+1
                    flag_close_eye=0
        elif EAR>=0.2 and proverka==1:
            flag2=1
            text="status driver - drive"
            if flag_close_eye==1:
                    count_triggers[0]=count_triggers[0]+1
                    flag_close_eye=0



        if proverka==1:
            #после опускания головы считалось время.
            if pitch_naklon_z>-10 and flag_naklon_head2==0:
                second_start3=time.time()
                flag_naklon_head2=1
            elif pitch_naklon_z<=-10:
                second_start3=second_end
                flag_naklon_head2=0
                if flag_naklon_head==1:
                    flag_naklon_head=0
                    count_triggers[1]=count_triggers[1]+1

            second_res3=second_end-second_start3
            print("naklon_sec = ",second_res3)
            if (second_res3>=2 ):#если голова наклонена 2 секунды, а потом поднимится, то +1 наклон
                text2_naklon='head tilted'
                song_sleepmp3_3()
                flag_naklon_head=1
            else:
                text2_naklon='head straight'

        elif proverka==0:
            text2_naklon='head straight'
            if flag_naklon_head==1:
                    count_triggers[1]=count_triggers[1]+1

                    flag_naklon_head=0
            flag_naklon_head=0

        cv2.putText(image,text2_naklon , (1, 50), cv2.FONT_HERSHEY_COMPLEX, 0.9, (0, 0, 0), 2)

        #открытие рта

        if yawn_detected==1:
            if flag3==1:
                second_start2=time.time()
                flag3=0
            second_res2=second_end-second_start2
            #print("second_res = ",second_res)

            if (second_res2>=1 ):#если рот открыт 1 секунды
                text3="rot open "+str(mouth_openness)
                flag_open_rot=1
                if rezhim=='2':
                    song_tiredwarcraft()
            else:
                text3="rot close "+str(mouth_openness)
                if flag_open_rot==1:
                    count_triggers[2]=count_triggers[2]+1
                    flag_open_rot=0
        elif yawn_detected==0:
            flag3=1
            text3="rot close "+str(mouth_openness)
            if flag_open_rot==1:
                    count_triggers[2]=count_triggers[2]+1
                    flag_open_rot=0

        #--------
        print("open rot count = ",count_triggers[2])
        print("close eye count = ",count_triggers[0])
        print("naklon count = ",count_triggers[1])

        #проверяю кол-во наклонов, закрытия глаз и зеваний

        if count_triggers[0]>3 or count_triggers[1]>3 or count_triggers[2]>3:
            if rezhim=='2':
                song_sleepwarcraft()
            else:
                song_sleepmp3_3()
            for i in range(3):
                count_triggers[i]=0

        cv2.putText(image,text3 , (1, 20), cv2.FONT_HERSHEY_COMPLEX, 0.9, (0, 0, 0), 2)
        cv2.putText(image,text , (1, 80), cv2.FONT_HERSHEY_COMPLEX, 0.9, (0, 0, 0), 2)

        # show the output image with the face detections + facial landmarks
        cv2.imshow("Output", image)
        if cv2.waitKey(1) & 0xff == ord('q'):
                break

    cv2.destroyAllWindows()
    cap.release()

def main():
    #print("выбери режим: 1 - обычный, 2 - варкрафт")
    #b=input()
    #print("режим = "+b)
    analis_face(1)
    #print(count_triggers)
    #print(count_triggers[0])



if __name__ == '__main__':
    main()
