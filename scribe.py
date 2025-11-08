import tkinter as tk
from tkinter import filedialog, Text

#Command line argument library
import sys

from tkinter import messagebox
from PIL import Image, ImageTk



#Base Class
class textEditor:
    #Init constructor
    def __init__(self, root, filename=None):
        #Store root variable for later reference
        self.root = root
        #Set window title
        self.root.title('Scribe')

        #Text widget for line numbers. Delete later if it makes things look weird.
        #-Black background, white foreground
        self.line_numbers = Text(self.root, width=4, bg='black', fg='white', state='disabled')
        #Place widget on left side of the window
        self.line_numbers.pack(side='left', fill='y')

        #Editable text widget
        self.text_area = Text(self.root, width=50, bg='dark green', fg='white')
        #Position on right, fill all available space
        self.text_area.pack(side='right',fill='both',expand=True)

        #Active file tracker
        self.current_file = 'no_file'

        #Update line numbers on input
        self.text_area.bind('<Key>',lambda e:self.update_line_numbers())
        self.text_area.bind('<Delete>',lambda e:self.update_line_numbers())

        #Menu bar
        self.menu = tk.Menu(self.root)
        #Attach to root window
        self.root.config(menu=self.menu)

        #Create a file submenu
        self.file_menu = tk.Menu(self.menu)
        #Add submenu to menu bar
        self.menu.add_cascade(label='file', menu=self.file_menu)
        #Add commands to submenu
        self.file_menu.add_command(label='Open',command=self.open_file)
        self.file_menu.add_command(label='Save',command=self.save_file)
        self.file_menu.add_command(label='Save As...',command=self.save_as_file)

        #Settings submenu
        self.appearance_menu = tk.Menu(self.menu)
        self.bg_menu = tk.Menu(self.appearance_menu)
        self.text_menu = tk.Menu(self.appearance_menu)
        self.menu.add_cascade(label="Settings",menu=self.appearance_menu)
        self.appearance_menu.add_cascade(label="Background Color",menu=self.bg_menu)
        self.appearance_menu.add_cascade(label="Text Color",menu=self.text_menu)
        #Define colors
        colors = ['white','black','red','green','blue','cyan','yellow','magenta','light grey','dark grey']
        #Set color list as options for background & text colors.
        for color in colors:
            self.bg_menu.add_command(label=color.capitalize(),command=lambda clr=color:self.set_bg(clr))
            self.text_menu.add_command(label=color.capitalize(),command=lambda clr=color:self.set_text(clr))

        #Context menu
        self.context_menu = tk.Menu(self.root, tearoff=0)
        #Command inits
        self.context_menu.add_command(label="Copy", command=self.copy_text)
        self.context_menu.add_command(label="Paste", command=self.paste_text)
        #Bind context menu to R-Mouse
        self.text_area.bind("<Button-3>", self.show_context_menu)

        #Check if filename was passed in using cmd line.
        if filename:
            self.open_file_from_path(filename)

        #If file is not saved when exit request is sent, create popup.
        #Create variable
        self.saved_content = self.text_area.get(1.0,"end-1c")
        #Bind function to on-close event.
        self.root.protocol("WM_DELETE_WINDOW",self.on_closing)


    def content_changed(self):
        return self.saved_content != self.text_area.get('1.0','end-1c')
    


    def set_bg(self, color):
        self.text_area.config(bg=color)

    def set_text(self, color):
        self.text_area.config(fg=color)


    def update_line_numbers(self):
        #Clear line numbers widget
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0','end')

        #Get number of lines in the text area
        number_of_lines = self.text_area.get('1.0','end-1 char').count("\n")+1
        line_numbers_string = '\n'.join(str(no) for no in range(1,number_of_lines+1))
        self.line_numbers.insert('1.0',line_numbers_string)

    def open_file(self):
        file_path = filedialog.askopenfilename(defaultextension=".txt", filetypes=[("All Files", "*.*"),("Text Files", "*.txt"),("Python Files","*.py")])
        #Check if file has been selected
        if file_path == "":
            file_path = None
        else:
            self.root.title(f"Scribe 0.1 - {file_path}")
            self.text_area.delete(1.0, tk.END)
            with open(file_path, "r") as file:
                #Read file and insert it into text area
                self.text_area.insert(1.0,file.read())
            self.current_file = file_path
            #Update call
            self.update_line_numbers()
    
    def open_file_from_path(self,file_path):
        #Set title of window
        self.root.title(file_path)
        #Clear text
        self.text_area.delete(1.0,"end")
        #Read & load file contents
        with open(file_path,"r") as file:
            self.text_area.insert(1.0,file.read())
        #Store file path
        self.current_file = file_path
        #Call line update
        self.update_line_numbers()

    def save_file(self):
        if self.current_file == "no_file":
            #If no current file is found, use save_as_file
            self.save_as_file()
        else:
            with open(self.current_file, "w") as file:
                file.write(self.text_area.get(1.0, tk.END))
        #Snapshot current writing as saved
        self.saved_content = self.text_area.get('1.0','end-1c')

    def save_as_file(self):
        #File path to save file
        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("All Files","*.*"),("Text Files","*.txt"),("Python Files","*.py")])

        #Check if file has been selected
        if file_path == "":
            file_path = None
        else:
            with open(file_path,"w") as file:
                file.write(self.text_area.get(1.0,tk.END))
            self.current_file = file_path
            self.root.title(self.current_file)
        #Snapshot current writing as saved
        self.saved_content = self.text_area.get('1.0','end-1c')

    #Context menu commands
    #Show menu
    def show_context_menu(self, event):
        self.context_menu.tk_popup(event.x_root, event.y_root)

    #Copy
    def copy_text(self):
        try:
            selected_text = self.text_area.selection_get()
            self.root.clipboard_clear()
            self.root.clipboard_append(selected_text)
        except:
            pass

    #Paste
    def paste_text(self):
        try:
            clipboard_text = self.root.clipboard_get()
            self.text_area.insert('insert', clipboard_text)
        except:
            pass
    
    #On closing function
    def on_closing(self):
        if self.content_changed():
            answer = tk.messagebox.askyesnocancel('Save Changes?','Current file has not been saved. Would you like to save your changes?')
            if answer == True:
                self.save_file()
                self.root.destroy()
            elif answer == False:
                self.root.destroy()


#Splash Screen
def show_splash_screen(duration=3000): #Duration is in milliseconds. 1k MS = 1 Second
    splash = tk.Tk()
    splash.title('Scribe')
    splash.geometry("512x512") #Width x Height
    image = Image.open("img/feather.png")
    photo = ImageTk.PhotoImage(image)
    label = tk.Label(splash,image=photo)
    label.image = photo
    label.pack()
    text = tk.Label(splash,text='Initializing...',font=('Helvetica',20),bg='black',fg='yellow')
    text.pack()
    splash.after(duration, splash.destroy)
    splash.mainloop()

if __name__ == "__main__":
    show_splash_screen()

    #Check if file name was entered in via command line
    filename = None
    if len(sys.argv) > 1:
        #Store filename if passed input > 1.
        filename = sys.argv[1]

    #Root Init
    root = tk.Tk()
    te = textEditor(root, filename)

    #Icon
    root.iconbitmap('icon.ico')

    #Start loop
    root.mainloop()
