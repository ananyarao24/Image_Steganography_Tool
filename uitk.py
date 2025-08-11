from tkinter import *
from tkinter import filedialog
import tkinter as tk
from PIL import Image, ImageTk
import os
from stegano import lsb

root=Tk()
root.title("Image Steganography Tool")
root.geometry("700x500+250+180")
root.resizable(False,False)
root.configure(bg="#2f4155")

#icon
image_icon=PhotoImage(file="Tree.png")
root.iconphoto(False,image_icon)

#first frame
f=Frame(root,bd=3,bg="Black",width=340,height=280,relief=GROOVE)
f.place(x=10,y=80)

lb1=Label(f,bg="Black")
lb1.place(x=40,y=10)

#Second frame
f2=Frame(root,bd=3,bg="white",width=340,height=280)
f2.place(x=350,y=80)

text1=Text(f2,font="Robote 12",bg="White",fg="Black")
text1.place(x=0,y=0,width=320,height=295)

scrollbar1=Scrollbar(f2)
scrollbar1.place(x=320,y=0,height=300)

scrollbar1.configure(command=text1.yview)
text1.configure(yscrollcommand=scrollbar1.set)

#Third frame
f3=Frame(root,bd=3,bg="#2f4155",width=330,height=100,relief=GROOVE)
f3.place(x=10,y=370)

Button(f3,text="Open Image",width=10,height=2,font="Ariel 14 bold").place(x=20,y=30)
Button(f3,text="Save Image",width=10,height=2,font="Ariel 14 bold").place(x=180,y=30)
Label(f3,text="Picture, Image, Photo File",bg="#2f4155",fg="Yellow").place(x=20,y=5)

#Fourth frame
f4=Frame(root,bd=3,bg="#2f4155",width=330,height=100,relief=GROOVE)
f4.place(x=360,y=370)

Button(f4,text="Hide Data",width=10,height=2,font="Ariel 14 bold").place(x=20,y=30)
Button(f4,text="Show Data",width=10,height=2,font="Ariel 14 bold").place(x=180,y=30)
Label(f4,text="Picture, Image, Photo File",bg="#2f4155",fg="Yellow").place(x=20,y=5)

root.mainloop()