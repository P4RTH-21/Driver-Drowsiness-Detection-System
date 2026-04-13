import cv2
import numpy as np
import mediapipe as mp
import pandas as pd
import os
import matplotlib.pyplot as plt
from datetime import datetime


class DriverMonitor:
    def __init__(self):

        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True
        )

        self.EAR_THRESHOLD=0.22
        self.MAR_THRESHOLD=2.0

        self.blink_count=0
        self.eye_closed_frames=0
        self.CONSEC_FRAMES=2

        self.eye_close_start=None
        self.SLEEP_TIME=5
        self.sleep_alert_given=False

        self.yawn_start=None
        self.YAWN_TIME=2
        self.yawn_alert_given=False

        self.WINDOW=5
        self.window_start=datetime.now()
        self.window_data=[]
        self.session_data=[]

    @staticmethod
    def dist(p1,p2):
        return np.linalg.norm(np.array(p1)-np.array(p2))

    def EAR(self,lm,idx,w,h):
        pts=[(int(lm[i].x*w),int(lm[i].y*h)) for i in idx]
        v1=self.dist(pts[1],pts[5])
        v2=self.dist(pts[2],pts[4])
        h1=self.dist(pts[0],pts[3])
        return (v1+v2)/(2*h1) if h1 else 0

    def MAR(self,lm,w,h):
        top=(int(lm[13].x*w),int(lm[13].y*h))
        bot=(int(lm[14].x*w),int(lm[14].y*h))
        l=(int(lm[78].x*w),int(lm[78].y*h))
        r=(int(lm[308].x*w),int(lm[308].y*h))
        return (self.dist(top,bot)/self.dist(l,r))*10

    # -------- STATES --------
    def update_states(self,ear,mar):
        now=datetime.now()
        blink=False
        sleep_event=False
        yawn_event=False
        sleeping_now=False

        # Sleep
        if ear<self.EAR_THRESHOLD:
            self.eye_closed_frames+=1
            if self.eye_close_start is None:
                self.eye_close_start=now

            closed=(now-self.eye_close_start).total_seconds()

            if closed>=self.SLEEP_TIME:
                sleeping_now=True
                if not self.sleep_alert_given:
                    sleep_event=True
                    self.sleep_alert_given=True
        else:
            if self.eye_closed_frames>=self.CONSEC_FRAMES:
                self.blink_count+=1
                blink=True
            self.eye_closed_frames=0
            self.eye_close_start=None
            self.sleep_alert_given=False

        # Yawn
        if mar>self.MAR_THRESHOLD and ear<0.3:
            if self.yawn_start is None:
                self.yawn_start=now

            open_time=(now-self.yawn_start).total_seconds()

            if open_time>=self.YAWN_TIME:
                if not self.yawn_alert_given:
                    yawn_event=True
                    self.yawn_alert_given=True
        else:
            self.yawn_start=None
            self.yawn_alert_given=False

        return blink,sleeping_now,sleep_event,yawn_event

    # -------- LOGGING --------
    def log_frame(self,ear,mar,blink,sleep_evt,yawn_evt):
        self.window_data.append({
            "EAR":ear,
            "MAR":mar,
            "Blink":blink,
            "SleepEvent":sleep_evt,
            "YawnEvent":yawn_evt
        })

        now=datetime.now()
        if (now-self.window_start).total_seconds()>=self.WINDOW:
            self.summarize()
            self.window_data=[]
            self.window_start=now

    def summarize(self):
        if not self.window_data: return
        df=pd.DataFrame(self.window_data)

        self.session_data.append({
            "Time":datetime.now().strftime("%H:%M:%S"),
            "AvgEAR":round(df["EAR"].mean(),3),
            "AvgMAR":round(df["MAR"].mean(),3),
            "Yawns":int(df["YawnEvent"].sum()),
            "SleepDetected":int(df["SleepEvent"].any())
        })

    # -------- REPORTS --------
    def save_reports(self):

        os.makedirs("reports",exist_ok=True)
        df=pd.DataFrame(self.session_data)

        # ⭐ Performance Score
        df["FatigueScore"]=(1-df["AvgEAR"])*50 \
                            +df["AvgMAR"]*5 \
                            +df["Yawns"]*10 \
                            +df["SleepDetected"]*30

        df["Performance"]=100-df["FatigueScore"]
        df["Performance"]=df["Performance"].clip(0,100)

        df.to_excel("reports/driver_session.xlsx",index=False)

        # Sleep graph
        plt.figure()
        plt.plot(df["SleepDetected"],marker='o')
        plt.title("Sleep Detection")
        plt.savefig("reports/sleep_graph.png")
        plt.close()

        # Yawn graph
        plt.figure()
        plt.plot(df["Yawns"],marker='o')
        plt.title("Yawns Over Time")
        plt.savefig("reports/yawn_graph.png")
        plt.close()

        # ⭐ Driver Performance Graph
        plt.figure()
        plt.plot(df["Performance"],marker='o')
        plt.title("Driver Performance Score")
        plt.ylim(0,100)
        plt.savefig("reports/performance_graph.png")
        plt.close()

        print("✅ All reports saved in 'reports' folder")


# -------- MAIN --------
def main():
    cap=cv2.VideoCapture(0)
    mon=DriverMonitor()

    L=[33,160,158,133,153,144]
    R=[362,385,387,263,373,380]

    while True:
        ret,frame=cap.read()
        if not ret: break

        h,w,_=frame.shape
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        res=mon.face_mesh.process(rgb)

        if res.multi_face_landmarks:
            lm=res.multi_face_landmarks[0].landmark

            ear=(mon.EAR(lm,L,w,h)+mon.EAR(lm,R,w,h))/2
            mar=mon.MAR(lm,w,h)

            blink,sleep_now,sleep_evt,yawn_evt=mon.update_states(ear,mar)
            mon.log_frame(ear,mar,blink,sleep_evt,yawn_evt)

            if sleep_now:
                cv2.putText(frame,"SLEEP ALERT!",(100,200),
                            cv2.FONT_HERSHEY_SIMPLEX,1.2,(0,0,255),4)

        cv2.imshow("Driver Monitor",frame)
        if cv2.waitKey(1)&0xFF==27: break

    mon.summarize()
    mon.save_reports()

    cap.release()
    cv2.destroyAllWindows()

if __name__=="__main__":
    main()