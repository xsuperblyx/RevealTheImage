
============================================================
             REVEAL THE IMAGE
              IMAGE GUESSING BATTLE
============================================================

1. PROJECT DESCRIPTION
------------------------------------------------------------

Reveal The Image is an interactive web-based application
developed as a Digital Image Processing (DIP) term project.

The application allows a teacher to upload an image and hide
its visual details using different image-processing
techniques. Participants join the game using a QR code and
try to identify the hidden image by submitting answers
within a limited time.

The project demonstrates three image-hiding techniques:

- Gaussian Blur
- Pixelation
- Noise

The application combines Digital Image Processing algorithms
with an interactive classroom guessing competition.


2. TECHNOLOGIES USED
------------------------------------------------------------

The project uses the following technologies:

- Python - main programming language.
- Flask - web framework for the application backend.
- OpenCV - image-processing operations.
- NumPy - numerical operations and noise generation.
- HTML - structure of the web pages.
- CSS - interface styling.
- JavaScript - dynamic page updates and communication
  with the backend.


3. PROJECT STRUCTURE
------------------------------------------------------------

The main project files and directories:

RevealTheImage.py
    Main Flask application and game logic.

image_processing/
    blur.py       - Gaussian Blur implementation.
    pixelation.py - Pixelation implementation.
    noise.py      - Noise generation.

templates/
    HTML pages for the Admin Panel, Projector Screen
    and Participant Page.

static/
    CSS and other static resources.

uploads/
    Directory for uploaded images.

requirements.txt
    Python dependencies.


4. SYSTEM REQUIREMENTS
------------------------------------------------------------

Before running the application, make sure you have:

- Python 3.9 or newer.
- pip (Python package installer).
- A modern web browser.
- A local Wi-Fi network if participants connect
  using their mobile devices.


5. INSTALLATION
------------------------------------------------------------

STEP 1. DOWNLOAD THE PROJECT

Download or clone the project repository:

https://github.com/xsuperblyx/RevealTheImage

Extract the project files if you downloaded a ZIP archive.


STEP 2. OPEN THE PROJECT DIRECTORY

Open a terminal in the main project directory,
where RevealTheImage.py is located.


STEP 3. CREATE A VIRTUAL ENVIRONMENT

Run the following command:

py -m venv .venv


STEP 4. ACTIVATE THE VIRTUAL ENVIRONMENT

For Windows PowerShell:

.venv\Scripts\Activate.ps1

For Windows Command Prompt:

.venv\Scripts\activate.bat


STEP 5. INSTALL DEPENDENCIES

Run:

py -m pip install -r requirements.txt


6. RUNNING THE APPLICATION
------------------------------------------------------------

After installing the dependencies, start the application:

py RevealTheImage.py

The Flask server starts on port 5000.

Open the following addresses in your browser:

ADMIN PANEL:
http://127.0.0.1:5000/admin

PROJECTOR SCREEN:
http://127.0.0.1:5000/screen

PARTICIPANT PAGE:
http://127.0.0.1:5000/join


7. HOW TO USE THE APPLICATION
------------------------------------------------------------

ADMIN PANEL

1. Open the Admin Panel.
2. Upload an image.
3. Enter the correct answer.
4. Select an image-hiding technique:
   - Gaussian Blur
   - Pixelation
   - Noise
5. Adjust the processing parameters.
6. Start the game round.


PARTICIPANT CONNECTION

1. Open the Projector Screen.
2. Scan the displayed QR code using a mobile device.
3. Enter a team name or select an existing team.
4. View the hidden image.
5. Submit an answer before the timer expires.


8. GAME MECHANICS
------------------------------------------------------------

Each round lasts 45 seconds and consists of three
difficulty levels:

HARD (0-15 seconds):
A correct answer earns 10 points.

MEDIUM (15-30 seconds):
A correct answer earns 7 points.

EASY (30-45 seconds):
A correct answer earns 5 points.

The image becomes progressively easier to recognize
as the round continues.

Correct answers receive points according to the current
difficulty level. Incorrect answers receive zero points.

At the end of the round, the original image and the
correct answer are revealed.


9. IMAGE PROCESSING TECHNIQUES
------------------------------------------------------------

GAUSSIAN BLUR

Gaussian Blur applies Gaussian smoothing to reduce image
details. It works by calculating weighted averages of
neighboring pixels.

Main adjustable parameters:
- Kernel Size
- Sigma


PIXELATION

Pixelation reduces the image resolution and enlarges it
again to create visible pixel blocks.

Main adjustable parameters:
- Pixel Size
- Interpolation Method

Supported interpolation methods:
- Nearest Neighbor
- Linear
- Cubic


NOISE

Noise adds random variations to image pixel values,
making image recognition more difficult.

Supported noise types:
- Gaussian Noise
- Salt-and-Pepper Noise

Main adjustable parameter:
- Noise Intensity


10. NETWORK ACCESS
------------------------------------------------------------

To allow participants to connect using their mobile devices:

1. Connect the computer running the Flask application
   and participant devices to the same local Wi-Fi network.
2. Make sure the application is running.
3. Display the QR code on the Projector Screen.
4. Participants can scan the QR code to access the game.

The application uses the local computer as the server.
Participant devices must be able to access it through
the local network.


11. NOTES
------------------------------------------------------------

- Uploaded images are processed during application runtime.
- The application is designed for local network use during
  classroom demonstrations.
- Team scores and game state are stored in application
  memory and are reset when the Flask server is restarted.
- Image-processing operations are performed using OpenCV
  and NumPy.


12. PROJECT REPOSITORY
------------------------------------------------------------

GitHub:
https://github.com/xsuperblyx/RevealTheImage


============================================================
                  END OF README
============================================================
