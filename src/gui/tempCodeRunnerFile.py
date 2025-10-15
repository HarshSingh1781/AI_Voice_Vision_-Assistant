from tkinter import Tk, Label, PhotoImage
import os

root = Tk()
root.title("Avatar Image Display")

image_path = os.path.join(os.path.dirname(__file__), "avatar.png")
if os.path.exists(image_path):
	try:
		img = PhotoImage(file=image_path)
		label = Label(root, image=img)
		label.pack()
	except Exception as e:
		label = Label(root, text=f"Error loading image: {e}")
		label.pack()
else:
	label = Label(root, text="avatar.png not found.")
	label.pack()

root.mainloop()