"""Your logo.

Put your own logo in the `assets` folder and call it `logo.png`
(replace the file that is already there). It then appears:

  * at the top of the sidebar
  * as the little icon in the browser tab

Good logos: a PNG with a transparent background, about 600 x 160 pixels
(wide) or a square. The sidebar is dark, so light-coloured logos look best.
If there is no logo file, the app shows the text name instead.
"""

import os

from modules.config import LOGO_FILE

# The folder that contains app.py (this file lives one level deeper, in modules/).
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def logo_path():
    """The full path of the logo file, or None if there is no logo."""
    path = os.path.join(PROJECT_FOLDER, LOGO_FILE)
    if os.path.exists(path):
        return path
    return None
