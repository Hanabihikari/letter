# Matrix Letter — Chris Maverick

A one-time interactive letter for Chris Maverick, built with Streamlit and an embedded HTML experience.

## Features
- Matrix-style digital envelope and code particle effects.
- Recipient/headline typography assembled from moving code particles.
- A genuine WebGL 3D bouquet rendered with Three.js: curved petal meshes, stems, leaves, flower centers, bouquet wrap and ribbon.
- Animated bouquet bloom and subtle 3D rotation.
- Browser video recording; MP4 is used when supported, otherwise WebM can be converted with FFmpeg.

## Deploy on Streamlit Community Cloud
1. Upload `app.py`, `requirements.txt`, `packages.txt`, and this README to a GitHub repository.
2. Create an app at https://share.streamlit.io/.
3. Select the repository and set the main file to `app.py`.

The 3D bouquet loads Three.js from jsDelivr, so the browser needs internet access. The 3D bouquet is a real WebGL scene, not a flat flower image. The current canvas video recorder records the 2D Matrix layer; the overlaid WebGL bouquet may not appear in that recording.
