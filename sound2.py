import winsound
from winsound import PlaySound
import random

def song_sleepmp3_3():
    PlaySound("sound/1_2.wav", winsound.SND_NOSTOP)
    return 0

def song_notfoundmp3_3():
    PlaySound("sound/1_3.wav", winsound.SND_NOSTOP)
    return 0

def song_foundmp3_3():
    PlaySound("sound/1_1.wav", winsound.SND_NOSTOP)
    return 0

#варкрафт 3
def song_foundwarcraft():
    a=random.randint(1,19)
    PlaySound("sound/found2/"+str(a)+".wav", winsound.SND_NOSTOP)
    return 0

def song_notfoundwarcraft():
    a=random.randint(1,6)
    PlaySound("sound/none2/"+str(a)+".wav", winsound.SND_NOSTOP)
    return 0

def song_sleepwarcraft():
    a=random.randint(1,12)
    PlaySound("sound/sleep2/"+str(a)+".wav", winsound.SND_NOSTOP)
    return 0

def song_tiredwarcraft():
    a=random.randint(1,12)
    PlaySound("sound/tired2/"+str(a)+".wav", winsound.SND_NOSTOP)
    return 0

if __name__ == "__main__":
    b=0
    while 1:
        b=input()
        print("asd = "+b)
        if(b=='1'):
            song_foundwarcraft()
        if(b=='2'):
            song_notfoundwarcraft()
        if(b=='3'):
            song_sleepwarcraft()
        if(b=='4'):
            song_tiredwarcraft()
        if (b=='5'):
            break
