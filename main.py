#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Mar 31 01:39:19 2022

@author: cyruskirkman and Paul Gan

This script acts to build the initial control panel at the beginning of the
experiment as the object: "ExperimenterControlPanel()." The object has many
potential inputs, and two buttons used to start or end the experiment.

This is the first visual GUI created from the RUN_READ_ME.py script.
"""

# The first variable declared is whether the program is the operant box version
# for pigeons, or the test version for humans to view. The variable below is 
# a T/F boolean that will be referenced many times throughout the program 
# when the two options differ (for example, when the Hopper is accessed or
# for onscreen text, etc.). It needs to be changed manually based on whether
# the program is running in operant boxes (True) or not (False).
operant_box_version = False

# First, relevant libraries are imported
from os import getcwd, mkdir, path as os_path
from sys import path as sys_path
from csv import reader, writer, QUOTE_MINIMAL
from tkinter import Tk, Label, Button, StringVar, OptionMenu, IntVar, \
    Radiobutton, BOTH

# Import hopper/other specific libraries from files on operant box computers
if operant_box_version:
    cwd = getcwd()
    sys_path.insert(0, str(os_path.expanduser('~')+"/OneDrive/Desktop/Hopper_Software"))
    import random_pigeon_paint
    # from hopper import HopperObject

# Next, declare the ExperimentalControlPanel (CP) object. 
class ExperimenterControlPanel(object):
    # The init function declares the inherent variables within that object...
    def __init__(self, Hopper):
        # First set up the operant box specific varaiables
        if operant_box_version:
            # Setup the data directory in "Documents"
            self.doc_directory = str(os_path.expanduser('~'))+"/Documents/"
            self.data_folder = "P032a_data" # The folder within Documents where subject data is kept
            self.data_folder_directory = str(os_path.expanduser('~'))+"/OneDrive/Desktop/Data/" + self.data_folder

            # Set hopper object to be a variable of self, so it can be referenced...
            # self.Hopper = HopperObject()
        else:
            self.data_folder_directory = getcwd() + "/data/"
            self.Hopper = None
        
        # setup the root Tkinter window
        self.control_window = Tk()
        self.control_window.title("Experimental Control Panel")
        self.control_window.geometry("235x315") # Dimensions of CP

        ##  Next, setup variables within the control panel
        # Dictionary to store parameters of all subjects names; subject names are keys
        self.settings_data = None

        # Store all pigeon names in a list
        self.pigeon_name_list = [key for key in self.read_settings()] # names are the keys

        self.pigeon_name_list.sort() # This alphabetizes the list
        self.subject_ID_label = Label(self.control_window, text="Pigeon Name:")
        self.subject_ID_label.grid(row=1,column=2) # This places the label
        self.subject_ID_variable = StringVar(self.control_window)
        self.subject_ID_variable.set("Select") # Set default selection to first element in list
        self.subject_ID_menu = OptionMenu(self.control_window, self.subject_ID_variable,
                                     *self.pigeon_name_list, command=self.set_pigeon_ID)
        self.subject_ID_menu.grid(row=2,column=2)

        # Set number of trials- 30, 60, 90, 120
        self.trial_number_list = ["30", "60", "90", "120"]
        self.trial_number_label = Label(self.control_window, text="Number of Trials:")
        self.trial_number_label.grid(row=3,column=2) # This places the label
        self.trial_number_variable = StringVar(self.control_window)
        self.trial_number_variable.set(self.trial_number_list[0])
        self.trial_number_menu = OptionMenu(self.control_window, self.trial_number_variable,
                                     *self.trial_number_list)
        self.trial_number_menu.grid(row=4,column=2)

        # Record data variable?
        self.record_data_label = Label(self.control_window,
                                       text = "Record data in separate data sheet?")
        self.record_data_label.grid(row=8,column=2)
        self.record_data_variable = IntVar()
        self.record_data_rad_button1 =  Radiobutton(self.control_window,
                                   variable = self.record_data_variable, text = "Yes",
                                   value = True)
        self.record_data_rad_button1.grid(row=9,column=2)
        self.record_data_rad_button2 = Radiobutton(self.control_window,
                                  variable = self.record_data_variable, text = "No",
                                  value = False)
        self.record_data_rad_button2.grid(row=10,column=2)
        self.record_data_variable.set(True) 

        # Start/exit buttons
        self.start_button = Button(self.control_window, text = 'Start program',
                              bg = "green2", command = self.build_chamber_screen)
        self.start_button.place(x=55, y=235)   #grid(row=15,column=1)
        self.exit_button = Button(self.control_window, text='Exit Program',
                             command=self.exit_program, bg = "red")
        self.exit_button.place(x=57, y=265)     #grid(row=16,column=1)
        self.control_window.mainloop() # This loops around the CP object
        self.MS = None # This will be the mainscreen object
        
    def set_pigeon_ID(self, pigeon_name):
        # This function checks to see if a pigeon's data folder currently 
        # exists in the respective "data" folder within the Documents
        # folder and, if not, creates one.
        if operant_box_version:
            try:
                if not os_path.isdir(self.data_folder_directory + pigeon_name):
                    mkdir(os_path.join(self.data_folder_directory, pigeon_name))
                    print("\n ** NEW DATA FOLDER FOR %s CREATED **" % pigeon_name.upper())
            except FileExistsError:
                print("Data folder for %s exists." % pigeon_name) 
        else:
            parent_directory = getcwd() + "/data/"
            if not os_path.isdir(parent_directory + pigeon_name):
                mkdir(os_path.join(parent_directory, pigeon_name))
                print("\n ** NEW DATA FOLDER FOR %s CREATED **" % pigeon_name.upper())

    def build_chamber_screen(self):
        # Once the green "start program" button is pressed, then the mainscreen
        # object is created and pops up in a new window. It gets passed the
        # important inputs from the control panel.
        if str(self.subject_ID_variable.get()) == "Select":
            print("Please select a subject")
            return
        else:
            print(f"\n - {int(self.trial_number_variable.get())}-TRIAL SESSION STARTED FOR {str(self.subject_ID_variable.get()).upper()}")

            self.settings_data = self.read_settings()

            # Selected pigeon's experimental parameters in a list
            parameters = self.settings_data[self.subject_ID_variable.get()]

            self.MS = MainScreen(
                self.Hopper,
                str(self.subject_ID_variable.get()), # subject_ID
                int(self.trial_number_variable.get()), # number of trials
                self.record_data_variable.get(),    # record data?
                parameters,  # subject's experimental parameters from settings.csv
                self.data_folder_directory
                )

    # parses through settings.txt for the subject's experimental parameters
    # returns a dict {subject1 : [color, p1, p2, p3, p4], ...} 
    # where p1 to p4 are probabilities of trials reinforced for the 4 cue colors respectively
    # An example of a valid entry is:
    
    # Bon Jovi, YRBG, 1, 0, 0.5, 0.5
    
    # Bon Jovi is subject name 
    # YRBG is a string of colors for (respectively): sub_cue (0.2), sub_cue (0.8), opt_cue (0.2), opt_cue (0.8)
    # 1, 0, 0.5, 0.5 are probabilities of reinforcement for the 4 cues above (respectively)
    
    # Note that only 0, 0.5, and 1 are valid reinforcement probabilities. Since sub, opt, and cho trials 
    # are built in chunks of 10, the cues with prob 0.2 occur only 2 times, and therefore cannot be multiplied
    # by decimals other than 0, 0.5, and 1 to produce integer-value numbers of trials.

    def read_settings(self):
        di = {}
        with open('settings.txt') as f:
            settings_data = reader(f, delimiter=',')
            for row in settings_data:
                row = [s.strip() for s in row] # strip off trailing and leading whitespaces
                di[row[0]] = row[1:] # add key-value pair to di
        return di

    def exit_program(self):
        # Quits program, exits TopLevel screen, and shuts down relays within 
        # the MS object. 
        try:
            self.MS.exit_program("Exiting main screen...")
        except:
            pass

"""
This is the primary mainscreen GUI that runs the entire experiment and is seen 
by pigeons. It is called within the ControlPanel object when the green "Start
Experiment" button is first pressed. 

The program tracks ALL pecks during "active" time (e.g., not during ITIs, TOs,
reinforcement intervals, etc.) and writes peck as a row in a data file. Each
row is tagged with an "event" label that differentiates whether the peck
occured in the background or on a certain key, and if it had a certain outcome.
Pecks are also trial and time stamped.

The base of the GUI on the mainscreen is called a "Canvas." It can be thought
of as a artistic canvas upon which all sorts of shapes can be drawn. Each of 
these shapes are called "Widgets," and can be turned into "buttons" by binding
a function to an event (like a mouse button press within its dimensions). In
this program, the main event will be pigeon pecks (which are akin to mouse key
presses), but they have the potential to be much more intricate.

The Tkinter package uses a function called "after()" to implement delays. It
differs from the sleep() function in that it doesn't "pause" ccode execution,
simply performs a function after a certain amount of time has passed. Multiple
after() statements can be called at once, but do not stack. The after() function
works like: 
    root.after(a_certain_amount_of_time, call_this_function)
If you need to call a function with inputs, you can use lambda:
    root.after(a_certain_amount_of_time, lambda: function(var1, var2))
    
It's also important to note that Tkinter's base time unit is milliseconds, not
seconds like in Python, so time intervals (like 5s) will often be written as
"5 * 1000" for ease of translation and manipulation.

Lastly, the current Canvas dimensions (and button coordinate layout) used here 
are formatted to fit the comparative scale of the operant box screens, but not
necessarily their explicit size. Therefore, when possible, the layout of
onscreen stimuli could be dynamically calculated as functions of proposed screen
scale dimensions, not as explicit numerical values (as I have done here).
"""
# First import relevant libraries
from tkinter import Toplevel, Canvas
from random import shuffle
from datetime import datetime, timedelta, date
from PIL import ImageTk, Image

import random_pigeon_paint

# Then, setup the MainScreen object
class MainScreen(object):
    
    def __init__(self, Hopper, subject_ID, trial_number, record_data, parameters, data_folder):
        self.root = Toplevel()
        self.root.title("Operant Box Touchscreen") # This is the title of the main screen window

        self.mainscreen_height = 600 # height of the experimental canvas screen
        self.mainscreen_width = 800 # width of the experimental canvas screen

        if operant_box_version: 
            # Keybind relevant keys
            self.cursor_visible = True # Cursor starts on...
            self.change_cursor_state() # turn off cursor UNCOMMENT
            self.root.bind("<c>", lambda event: self.change_cursor_state()) # bind cursor on/off state to "c" key
            self.root.bind("<Escape>", self.exit_program) # bind exit program to the "esc" key
            # Then fullscreen (on a 800x600p screen)
            self.root.attributes('-fullscreen', True)
            self.mastercanvas = Canvas(self.root,
                                   bg="black")
            self.mastercanvas.pack(fill=BOTH, expand=True)
        else: 
            # No keybinds and  800x600p fixed window
            self.mastercanvas = Canvas(self.root,
                                   bg="black",
                                   height=self.mainscreen_height,
                                   width=self.mainscreen_width)
            self.mastercanvas.pack()

        self.Hopper = Hopper
        self.parameters = parameters
        self.data_folder = data_folder

        self.cue_colors_dict = {'B' : ['X.png', 'bc'], # blue
                                'R': ['Y.png', 'rc'],  # red
                                'Y' : ['W.png', 'yc'], # yellow
                                'G' : ['Z.png', 'gc']} # green

        #                    -Choice Keys-        --------------Cues--------------
        #                                         -----sub-----      -----opt-----
        #                   1            2         1        2         3         4
        #                 pink        yellow      These positions will be populated by images 
        #                 suboptimal  optimal     of cues in the order defined in parameters[1]
        self.filenames = ['IL1.png', 'IL2.png'] # ...      ...       ...       ...

        # Note: order in img_labels corresponds EXACTLY to the above list of filenames.
        # Used as tag ids throughout various functions and in output data file
        # bc = blue circles, etc.
        self.img_labels = ['sub', 'opt'] # ...      ...       ...       ...

        for color_letter in self.parameters[0]: # loop through letters in the string
            self.filenames.append(self.cue_colors_dict[color_letter][0])  # add img name to filenames
            self.img_labels.append(self.cue_colors_dict[color_letter][1]) # add cue labels to img_labels

        self.mc_width = int(self.mastercanvas['width'])
        self.mc_height = int(self.mastercanvas['height'])

        ## Load and scale images to desired dimensions
        # Scaling of stimuli relative to window height
        choice_key_scale_factor = 0.2   # mandala image scale factor, from 0-1
        cue_scale_factor = 0.2          # cue image scale factor, from 0-1

        self.choice_key_dims = [int(self.mc_height * choice_key_scale_factor)] * 2
        self.circle_dims = [int(self.mc_height * cue_scale_factor)] * 2 

        self.stimuli_coords = [(self.mc_width//4, self.mc_height//2),     # left coords
                               (self.mc_width//4 * 3, self.mc_height//2)] # right coords

        # dictionary to store images, identified by id from img_labels
        self.images = {} 

        # Resize and store images in dictionary "images"
        for i, fn in enumerate(self.filenames):
            file = os_path.join('sprites', fn)
            img_file = Image.open(file)
            if i in [0,1]:  # mandalas
                resized_img = img_file.resize(self.choice_key_dims, Image.ANTIALIAS)
            else:           # circles
                resized_img = img_file.resize(self.circle_dims, Image.ANTIALIAS)
            new_img = ImageTk.PhotoImage(resized_img)
            self.images[self.img_labels[i]] = new_img

        ## Next are all the key bound functions:
        # change_cursor_state("event") # turn off cursor UNCOMMENT
        self.root.bind("<c>", self.change_cursor_state) # bind cursor on/off state to "c" key
        self.root.bind("<Escape>", self.exit_program) # bind exit program to the "esc" key
    
        ## Set the pertinent variables given in the command window
        self.subject_ID = subject_ID
        self.number_of_trials = trial_number
        self.record_data = record_data

        self.trials_per_block = 30          # number of trials in each block
        self.curr_block = 0                 # current block number
        self.current_trial_counter = 0      # trial counter for entire session
        self.current_trial_in_block = 0     # trial counter for current block
        self.choice_key_pos = 0             # 0=left, 1=right
        self.choice_selected_pos = 0        # 0=left, 1=right
        self.to_reverse = 0                 # 0=default order, 1=reversed order
        self.current_trial_type = "NA"      # set to current trial type during build_choice_keys()
        self.reinforced = "NA"              # set to yes / no during display_cues()
        
        ## Next, define the concrete within-session variables
        # Timing variables
        self.start_time = datetime.now()    # This will be reset once the session actually starts
        self.session_duration = datetime.now() + timedelta(minutes = 120)
        self.ITI_duration = 1 * 1000        # duration of inter-trial interval (ms)
        self.target_duration = 30 * 1000     # how long the target is onscreen (in ms) 
        self.TO_duration = 2 * 1000         # duration of timeout (ms)
        self.hopper_duration = 2 * 1000     # duration of accessible hopper(ms)
        
        # Variables used to calculate choice latency: 
        # choice_latency: choice_taken_time - choice_key_presentation_time
        self.timer_start = None
        self.timer_end = None
        self.choice_latency = "NA"

        # dict storing outcomes for each trial type in the correct frequencies
        self.stimuli_outcomes_dict = self.generate_stimuli_outcomes()

        #                                                          (trial_type, reverse_order?)
        # Initialize trial block, consisting of a shuffled list of (cho/sub/opt, 0/1)
        self.trials_list = self.generate_trials()
        self.trial_ptr = 0
        
        # dict storing positions of pointers to order_dict for each trial type
        self.ptrs_dict = {'cho_'+self.img_labels[0] : 0, 
                          'cho_'+self.img_labels[1] : 0, 
                          self.img_labels[0] : 0, 
                          self.img_labels[1] : 0}
        
        # dict storing 4 lists (with keys: sub, opt, cho_sub, cho_opt) of values 0-9 
        # which will be indexed by ptrs stored in ptrs_dict
        self.order_dict = self.generate_random_order(self.stimuli_outcomes_dict)

        # dict storing 4 lists (with keys: cho_sub, cho_opt, sub, opt) of values 0, 1
        # which will be indexed by ptrs stored in ptrs_dict
        self.pos_dict = self.generate_pos_dict()
        
        # These are additional "under the hood" variables that need to be declared
        self.max_number_of_trials = trial_number # Max number of trials within a session
        self.session_data_frame = [] # This where trial-by-trial data is stored
        self.choice_occurred = False
        self.cursor_visible = False
        self.date = date.today().strftime("%y-%m-%d")
        self.myFile_loc = 'FILL' # To be filled later on after Pig. ID is provided (in set vars func)
        
        ## Finally, start the recursive loop that runs the program:
        self.place_birds_in_box()

    def place_birds_in_box(self):
        # This is the default screen run until the birds are placed into the
        # box and the space bar is pressed. It then proceedes to the ITI.
        self.root.bind("<space>", self.ITI) # bind cursor state to "c" key
        self.mastercanvas.create_text(350,300,fill="white",font="Times 20 italic bold",
                    text="Place bird in box, then press space")

    """
    A schematic of function calls in a trial loop is shown below:
        
        ITI ------>   build_choice_keys    ---->   suboptimal_choice 
        ^                                                OR      
        |                                           optimal_choice
        |                                                |
        |                                                |
        |                                                v
    provide_food  <---  provide_food_caller  <----    display_cues 
        OR
    time_out_func

    """                

    # Every trial (including the first) "starts" with an ITI. The ITI function
    # does several different things:
    #   1) Checks to see if any session constraints have been reached
    #   2) Resets the hopper and any trial-by-trial variables
    #   3) Sets the start time, if it's the first trial
    #   4) Increases the trial counter by one
    #   5) Moves on to the next trial after a delay
    
    def ITI(self, event):
        # This function just clear the screen. It will be used a lot in the future, too.
        self.clear_canvas()
        
        # First, check to see if any session limits have been reached (e.g.,
        # if the max time or reinforcers earned limits are reached).
        if self.current_trial_counter == self.max_number_of_trials:
            print("Token max reached")
            self.exit_program("event")
            return
        elif self.current_trial_in_block == self.trials_per_block: # new block
            self.current_trial_in_block = 0 
            self.curr_block += 1 

            # generate new block of trials
            self.trials_list = self.generate_trials() 

            # reset ptrs to 0
            self.ptrs_dict = {'cho_'+self.img_labels[0] : 0, 
                            'cho_'+self.img_labels[1] : 0, 
                            self.img_labels[0] : 0, 
                            self.img_labels[1] : 0} 
            self.trial_ptr = 0
            
            # generate new dictionary of randomized trial orders and positions
            self.order_dict = self.generate_random_order(self.stimuli_outcomes_dict)
            self.pos_dict = self.generate_pos_dict()

            print("New block created")
            self.root.after(self.ITI_duration, self.present_target)
        elif datetime.now() >= (self.session_duration):
           print("Time max reached")
           self.exit_program("event")
           return
        # Else, after a timer move on to trial. Note that,
        # although the after() function is given here, the rest of the code 
        # within this function is still executed before moving on.
        else: 
            self.root.after(self.ITI_duration, self.present_target)
            
        if operant_box_version:
            # This calls the Hopper function to turn it off, and resets other variables
            self.Hopper.change_hopper_state("Off")
        else:
            self.mastercanvas.delete("all") # Delete all objects
            self.mastercanvas.create_text(400,300,fill="white",font="Times 20 italic bold",
                text=f"ITI ({int(self.ITI_duration/1000)} s)")
        
        # Give terminal ITI text/feedback
        print(f"{int(self.ITI_duration/1000)} ITI...") # Terminal feedback...

        # Unbind all keys
        self.mastercanvas.unbind_all("<Button-1>")
            
        # If this is the first trial, reset start time to match
        if self.current_trial_counter == 0:
            self.start_time = datetime.now()

        # Increase trial counter by one
        self.current_trial_counter += 1
        self.current_trial_in_block += 1

        # Reset variables
        self.choice_occurred = False
        self.current_trial_type = "NA"
        self.reinforced = "NA"

        # Reset choice latency variables
        self.choice_latency = "NA"
        self.timer_start = None
        self.timer_end = None
    
    def build_choice_keys(self, active):
        # This is a function that builds the choice keys on the Tkinter
        # Canvas. The Tkinter code (and geometry) may appear a little dense
        # here, but it follows many of the same rules.
        
        # First, build the background. This basically builds a button the size of 
        # screen to track any pecks; buttons built on top of this button will
        # NOT count as background pecks but as key pecks. Once a peck is made,
        # it is appended to the data matrix.
        
        self.clear_canvas()
        
        # create a rectangle the size of the window to bind our peck-tracking function
        self.mastercanvas.create_rectangle(0,0, self.mc_width, self.mc_height, 
                                fill = "black", outline = "black", tag = "bkgrd")
        # bind our peck-tracking function
        self.mastercanvas.tag_bind("bkgrd", "<Button-1>", 
                    lambda event, evtname="background_peck" : self.peck(event, evtname))
        
        ## Store callback functions in a list
        #            suboptimal callback     optimal callback
        callbacks = [self.suboptimal_choice, self.optimal_choice] 

        # create dict to map trial type to a list of choice keys to display
        # where sub = pink mandala,     opt = yellow mandala
        di = {'cho' : self.img_labels[0:2],               # 'cho' : ['sub', 'opt'] 
              self.img_labels[0] : [self.img_labels[0]],  # 'sub' : ['sub']   
              self.img_labels[1] : [self.img_labels[1]]}  # 'opt' : ['opt']                    
        
        self.current_trial_type = self.trials_list[self.trial_ptr][0] # cho, sub, or opt
        self.to_reverse = self.trials_list[self.trial_ptr][1] # 0, 1

        # if the current trial type's second element is a 1, 
        # we reverse its default print position. This way, 50% of suboptimal/optimal choice
        # keys will display on the left side, and the other 50% on the right side
        if self.to_reverse == 1:
            di[self.current_trial_type].reverse()  # reverse image label order
            callbacks.reverse()  # reverse callback function list order

        # start timer for choice_latency
        self.timer_start = datetime.now()

        # for each choice key in the trial type's list (see di above)
        for key in di[self.current_trial_type]:
            self.choice_key_pos = self.get_stimuli_coords_index(key, self.to_reverse)
            # draw choice keys (pink/yellow mandalas)
            self.mastercanvas.create_image(self.stimuli_coords[self.choice_key_pos], anchor='center', 
                                            image=self.images[key])
            w, h = self.choice_key_dims

            # create invisible circle to serve as button, since images are rectangular 
            # and directly binding the images would produce rectangular buttons 
            self.mastercanvas.create_oval(self.stimuli_coords[self.choice_key_pos][0]-w//2, 
                                          self.stimuli_coords[self.choice_key_pos][1]-h//2,
                                          self.stimuli_coords[self.choice_key_pos][0]+w//2, 
                                          self.stimuli_coords[self.choice_key_pos][1]+h//2,
                                          fill="", outline="", tag=key)

            # this binds the next function in sequence to the invisible circle button
            self.mastercanvas.tag_bind(key, "<Button-1>", callbacks[self.choice_key_pos])
            
            # this binds the peck tracker function to the choice key
            self.mastercanvas.tag_bind(key, "<Button-1>", 
                                    lambda event, evtname=key+"_choice_selected" : self.peck(event, evtname), 
                                    add="+") # this add="+" tells event dispatcher to add the 
                                             # second handler list rather than just replacing the first

    ## Either suboptimal_choice() OR optimal_choice is called every trial

    # suboptimal, pink mandala
    def suboptimal_choice(self, event):
        self.clear_canvas()
        self.timer_end = datetime.now()
        self.choice_selected_pos = 1 if (self.to_reverse == 1) else 0
        # if self.timer_end and self.timer_start:
        self.choice_latency = self.timer_end - self.timer_start
        self.choice_occurred = True
        self.display_cues(self.img_labels[0])

    # optimal, yellow mandala
    def optimal_choice(self, event):
        self.clear_canvas()
        self.timer_end = datetime.now()
        self.choice_selected_pos = 0 if (self.to_reverse == 1) else 1
        # if self.timer_end and self.timer_start:
        self.choice_latency = self.timer_end - self.timer_start
        self.choice_occurred = True
        self.display_cues(self.img_labels[1])

    # display colored circles cues, then provide food accordingly
    def display_cues(self, choice):
        self.clear_canvas()

        # tag bind background to track background pecks
        self.mastercanvas.create_rectangle(0,0, self.mc_width, self.mc_height, 
                                fill = "black", outline = "black", tag = "bkgrd")
        self.mastercanvas.tag_bind("bkgrd", "<Button-1>", 
                                lambda event, evtname="background_peck" : self.peck(event, evtname))

        trial = self.trials_list[self.current_trial_in_block - 1]

        # the variable lab is the key used to reference values in 
        # the order_dict {cho_opt : [...], cho_sub : [...], opt : [...], sub : [...]}, as well as 
        # the ptrs_dict {cho_opt : 0, cho_sub : 0, opt : 0, sub : 0}
        if trial[0] == 'cho': # choice
            lab = 'cho_'
        else: # optimal/suboptimal
            lab = ""
        lab += choice   # append "opt" / "sub" based on which choice key was chosen

        order_list = self.order_dict[lab] # get the list containing [0-9] of the current trial type
        ptr = self.ptrs_dict[lab] # get the pointer position of the current trial type

        # key_num is a number in range 0-9 that indexes the outcome/trial 
        # from outcome lists in stimuli_outcomes_dict
        key_num = order_list[ptr] 
        stimulus = self.stimuli_outcomes_dict[choice][key_num]

        # update current trial, used in data recording
        self.reinforced = "yes" if (stimulus[1] == 1) else "no"

        # stimulus[0] is id of image (see all ids in img_labels list of constructor)
        img_id = stimulus[0]

        # draw double-circle cue at location of choice key selection
        self.mastercanvas.create_image(self.stimuli_coords[self.choice_selected_pos], anchor='center', 
                                    image=self.images[img_id], tag=lab)
        
        # bind peck function to cue to track any pecks on the cue
        self.mastercanvas.tag_bind(lab, "<Button-1>", 
                    lambda event, evtname=img_id+"_peck" : self.peck(event, evtname))

        # display cues for duration specified in target_duration, then proceed to reinforcement handler
        self.root.after(self.target_duration, lambda : self.provide_food_caller(stimulus))

        # advance pointers
        self.ptrs_dict[lab] += 1 
        self.trial_ptr += 1
    
    # reinforcement handler
    def provide_food_caller(self, stimulus):
        self.clear_canvas()
        if stimulus[1] == 1: # reinforcement
            self.provide_food()  # dispense food, then calls ITI
        else: # no reinforcement
            self.time_out_func() # proceeds to ITI after a timeout

    # Post-choice contingencies: always either reinforcement (provide_food)
    # or time-out (time_out_func). Both lead back to the next trial's ITI,
    # thereby completing the loop.
    
    def provide_food(self):
        self.clear_canvas()

        # This function is contingent upon correct and timely choice key
        # response. It opens the hopper and then leads to ITI after a preset
        # reinforcement interval (i.e., hopper down duration)
        if operant_box_version:
            self.Hopper.change_hopper_state("On") # turn on hopper
        self.root.after(self.hopper_duration, lambda: self.ITI(None))

    # Function is called when trial results in no reinforcement
    def time_out_func(self):
        self.clear_canvas()
        if operant_box_version:
            self.Hopper.change_hopper_state("Off")
        else:
            self.mastercanvas.create_text(400,300,fill="white",font="Times 20 italic bold",
                            text="Time out (%ds)" % (self.TO_duration/1000))
        print("TO period...")
        self.root.after(self.TO_duration, lambda: self.ITI(None))

    # function to return the correct locations to print circle stimuli
    # called by build_choice_keys and display_cues
    def get_stimuli_coords_index(self, choice_key, to_reverse):
        # choice keys are stored in positions 0 and 1 of img_labels
        pos_dict = {self.img_labels[0] : 0, self.img_labels[1] : 1} 
        inverted_pos_dict = {self.img_labels[0] : 1, self.img_labels[1] : 0}

        if to_reverse == 0: # if choice keys in normal order
            return pos_dict[choice_key]
        else:               # if choice keys in reverse order
            return inverted_pos_dict[choice_key]

    # Create a block of trials: cho=choice, sub=suboptimal, opt=optimal
    # (trial_type, reverse_order?)
    def generate_trials(self):
        # total length 30; 10 of each trial type
        trials = [('cho', 0), ('cho', 1), 
                  (self.img_labels[0], 0), (self.img_labels[0], 1), 
                  (self.img_labels[1], 0), (self.img_labels[1], 1)] * 5
        shuffle(trials) # shuffle
        return trials

    # Create dictionary of stimuli and food outcomes {'sub' : [...], 'opt' : [...]}
    # Each outcome list contains 10 outcomes in the respective frequencies of each outcome type
    # Each outcome encodes information on which cue will be displayed, 
    # as well as whether reinforcement is applied 
    def generate_stimuli_outcomes(self):
        # initialize empty dict, we will populate this with outcomes and then return it
        di = {} 
        p1, p2, p3, p4 = [float(p) for p in self.parameters[1:]]

        # cues for suboptimal choice key
        # 0.2 blue circles, 100% reinforcement probability 
        # 0.8 red circles, 0% reinforcement probability
        di[self.img_labels[0]] = [(self.img_labels[2], 1)] * int(2 * p1) + [(self.img_labels[2], 0)] * int(2 * (1 - p1)) + \
                                 [(self.img_labels[3], 1)] * int(8 * p2) + [(self.img_labels[3], 0)] * int(8 * (1 - p2))

        # cues for optimal choice key
        # 0.2 yellow circles, 50% reinforcement probability
        # 0.8 green circles, 50% reinforcement probability
        di[self.img_labels[1]] = [(self.img_labels[4], 1)] * int(2 * p3) + [(self.img_labels[4], 0)] * int(2 * (1 - p3)) + \
                                 [(self.img_labels[5], 1)] * int(8 * p4) + [(self.img_labels[5], 0)] * int(8 * (1 - p4))
        return di
    
    # Create a dictionary containing shuffled lists of 
    # pointers to outcomes with respect to each trial type
    # cho has two lists, since it can lead to opt / sub
    # {cho_opt : [0, ... , 9], cho_sub : [0, ... , 9], opt : [0, ... , 9], sub : [0, ... , 9]}
    def generate_random_order(self, di):
        indices_dict = {}
        for key in di:
            li = [i for i in range(len(di[key]))]
            indices_dict[key] = li
            indices_dict['cho_'+key] = li.copy()
        # shuffle all 4 lists
        for key in indices_dict:
            shuffle(indices_dict[key])
        return indices_dict

    # this function generates a dictionary containing 4 lists of length 10 
    # containing 0s and 1s at equal frequencies. The list will be indexed by pointers stored in ptrs_dict
    # display_pos_dict = {'cho_sub' : [0,1 at 0.5 frequency], 'cho_opt' : [], 'opt' : []. 'sub' : []}
    def generate_pos_dict(self):
        display_pos_dict = {'cho' + self.img_labels[0] : [0,1] * 5, 
                            'cho' + self.img_labels[1] : [0,1] * 5,
                            self.img_labels[0] : [0,1] * 5,
                            self.img_labels[1] : [0,1] * 5}
        for key in display_pos_dict:
            shuffle(display_pos_dict[key]) # shuffle list of 0s and 1s
        return display_pos_dict

    # writes data for all pecks (background or non-background pecks)
    def peck(self, event, eventName):
        # append data to session dataframe
        self.write_data(event, eventName)
            
    def write_data(self, event, event_type):
        # This function writes a new data line after EVERY peck. Data is
        # organized into a matrix (just a list/vector with two dimensions,
        # similar to a table). This matrix is appended to throughout the 
        # session, then written to a .csv once at the end of the session.
        if event != "no_event": 
            x, y = event.x, event.y
        else: # There are certain data events that are not pecks.
            x, y = "NA", "NA"

        # rename trial types
        if self.current_trial_type == 'cho':
            trial_type = 'choice'
        elif self.current_trial_type == 'sub':
            trial_type = 'forced_suboptimal'
        elif self.current_trial_type == 'opt':
            trial_type = 'forced_optimal'
        else:
            trial_type = "NA"

        # write choice_latency only on choice_selected event lines
        latency = self.choice_latency if ("choice_selected" in event_type) else "NA"

        data = [
            self.current_trial_counter, # trial number: 1 ~ max_trials
            str(datetime.now() - self.start_time), # time elapsed
            trial_type,      # current trial type: ch=choice, sub=forced suboptimal, opt=forced optimal
            event_type,      # if non-peck: Target_presented, etc. if peck: background_peck, opt_choice_selected, gc_peck, rc_peck, etc.
            x,               # x coordinate of peck
            y,               # y coordinate of peck
            latency,         # duration between choice key presentation and selection; only written on choice_selected lines
            self.reinforced, # yes- if reinforced with food;   no- if not reinforced;   NA- if not applicable or undetermined
            self.subject_ID, # subject name
            date.today().strftime("%y-%m-%d")] # today's date in yy-mm-dd

        # append data to session dataframe
        self.session_data_frame.append(data)

        # write console output
        print(f"> Trial {self.current_trial_counter} | {trial_type} | {event_type} | {latency} | {self.reinforced}")

    # Column headers
    # header_list = ["TrialNum", "TimeElapsed", "TrialType", "EventType", "Xcoord", "Ycoord", "ChoiceLatency", "Reinforced", "Subject", "Date"]

    def present_target(self):
        # First, we'll clear the canvas and rebuild all the keys (with Choice
        # key(s) are now active, and O-key inactive). It's important to do this
        # before the target because one of the "buttons" in that function is 
        # the fullscreen black background. Note that, thoiugh these functions
        # are executed sequentially in an order that may seem unintuitive,
        # they all occur within such a small time scale that they appear
        # simultaneous.
        self.build_choice_keys(True)

        # As soon as the target is presented, the timestamp is then documented 
        # in the data matrix, so it can be used to later derive the reaction
        # time on the choice key following target presentation
        self.write_data("no_event", "target_presented")

    # %% Outside of the main loop functions, there are several additional
    # repeated functions that are called either outside of the loop or 
    # multiple times across phases.
        
    def change_cursor_state(self, event):
        # This function keybinds the cursor state to "c" key. 
        # May need to update accessibility settings on your machince.
        if self.cursor_visible: # If cursor currently on...
            self.root.config(cursor="none") # Turn off cursor
            print("### Cursor turned off ###")
            self.cursor_visible = False
        else: # If cursor currently off...
            self.root.config(cursor="") # Turn on cursor
            print("### Cursor turned on ###")
            self.cursor_visible = True
        
    def clear_canvas(self):
         # This is by far the most called function across the program. It
         # deletes all the objects currently on the Canvas. A finer point to 
         # note here is that objects still exist onscreen if they are covered
         # up (rendering them invisible and inaccessible); if too many objects
         # are stacked upon each other, it can may be too difficult to track/
         # project at once (especially if many of the objects have functions 
         # tied to them. Therefore, its important to frequently clean up the 
         # Canvas by literally deleting every element.
        self.mastercanvas.delete("all")
        
    def exit_program(self, event): 
        # This function can be called two different ways: automatically (when
        # time/reinforcer session constraints are reached) or manually (via the
        # "End Program" button in the control panel or bound "esc" key).
            
        # The program does a few different things:
        #   1) Return hopper to down state, in case session was manually ended
        #       during reinforcement (it shouldn't be)
        #   2) Turn cursor back on
        #   3) Writes compiled data matrix to a .csv file 
        #   4) Destroys the Canvas object 
        #   5) Calls the Paint object, which creates an onscreen Paint Canvas.
        #       In the future, if we aren't using the paint object, we'll need 
        #       to 
        def other_exit_funcs():
            if operant_box_version:
                self.Hopper.change_hopper_state("Off")
            if not self.cursor_visible:
                self.change_cursor_state("event") # turn cursor back on, if applicable
            print("\n GUI window exited")
            self.write_comp_data() # write data
            self.root.destroy() # destroy Canvas

        self.clear_canvas()
        other_exit_funcs()

        print("\n You may now exit the terminal and operater windows now.")
        # random_pigeon_paint.Paint(self.subject_ID) # call paint object
        
    def write_comp_data(self):
        self.write_data("no_event", "Session_end")
        if self.record_data : # If experimenter has choosen to automatically record data in seperate sheet:
            # Column headers
            header_list = ["TrialNum", "TimeElapsed", 
                           "TrialType", "EventType", 
                           "Xcoord", "Ycoord", 
                           "ChoiceLatency", "Reinforced", 
                           "Subject", "Date"]

            myFile_loc = self.data_folder + f"{self.subject_ID}/{self.subject_ID}_{datetime.now().strftime('%y-%m-%d_%H.%M.%S')}_P031_data.csv" # location of written .csv
            # This loop writes the data in the matrix to the .csv              
            edit_myFile = open(myFile_loc, 'w')
            with edit_myFile as myFile:
                w = writer(myFile, quotechar='|', quoting=QUOTE_MINIMAL)
                w.writerows([header_list]) # Write all column headers for trial data in first row
                w.writerows(self.session_data_frame) # Write all event/trial data 

# Change this import to the name of whichever file Hopper will import from
import RUN_READ_ME

if __name__ == '__main__':
    hopper = RUN_READ_ME.Hopper()
    ExperimenterControlPanel(hopper)