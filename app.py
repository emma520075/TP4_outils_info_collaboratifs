import streamlit as st  # Interface web
from PIL import Image   # Ouverture des images
from PIL.ExifTags import TAGS, GPSTAGS  # Lecture EXIF

st.title("TP 4 – Outils informatique collaboratifs (1)")

# UPLOAD DE L’IMAGE
uploaded_file = st.file_uploader("Insérez une photographie", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)

    # Affichage de l'image
    st.image(image, caption="Image chargée", width="stretch")

    # 2) FORMULAIRE
    with st.form("exif_form"):
        photo_name = st.text_input("Nom de la photo", uploaded_file.name)
        description = st.text_area("Description de la photo")
        submit_button = st.form_submit_button("Valider")

        if submit_button:
            st.success("Informations enregistrées !")
            st.write("**Nom :**", photo_name)
            st.write("**Description :**", description)

    # 3) LECTURE DES METADONNÉES EXIF
    st.subheader("Métadonnées EXIF repérées")

    exif_data = image.getexif()  # Métadonnées

    if exif_data:
        exif_dict = {}

        # On convertit chaque ID EXIF en nom que l'on peut lire
        for tag_id, value in exif_data.items():
            tag = TAGS.get(tag_id, tag_id)  # ID = nom EXIF lisible
            exif_dict[tag] = value

        if len(exif_dict) > 0:
            # Affichage
            for key, val in exif_dict.items():
                st.write(f"**{key} :** {val}")
        else:
            st.info("Aucune donnée EXIF n’a été trouvée dans cette image.")
    else:
        st.info("Cette image ne contient pas de données EXIF.")

