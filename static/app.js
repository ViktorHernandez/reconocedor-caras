const form = document.getElementById("upload-form");
const input = document.getElementById("image");
const dropzone = document.getElementById("dropzone");
const fileName = document.getElementById("file-name");
const preview = document.getElementById("preview");
const previewImage = document.getElementById("preview-image");
const button = document.getElementById("submit-button");
const statusBox = document.getElementById("status");
const result = document.getElementById("result");
const resultImage = document.getElementById("result-image");
const count = document.getElementById("count");
const MAX_SIZE = 8 * 1024 * 1024;
const allowedTypes = ["image/jpeg", "image/png", "image/webp"];

function setStatus(message, error = false) {
    statusBox.textContent = message;
    statusBox.classList.toggle("error", error);
}

function showPreview(file) {
    const url = URL.createObjectURL(file);
    previewImage.src = url;
    preview.classList.remove("hidden");
    fileName.textContent = file.name;
}

function validateFile(file) {
    if (!file) {
        return "Selecciona una imagen.";
    }
    if (!allowedTypes.includes(file.type)) {
        return "Formato no permitido. Usa JPG, JPEG, PNG o WEBP.";
    }
    if (file.size > MAX_SIZE) {
        return "La imagen supera el limite de 8 MB.";
    }
    return "";
}

function selectFile(file) {
    const error = validateFile(file);
    if (error) {
        input.value = "";
        preview.classList.add("hidden");
        fileName.textContent = "Ninguna imagen seleccionada";
        setStatus(error, true);
        return;
    }
    const transfer = new DataTransfer();
    transfer.items.add(file);
    input.files = transfer.files;
    showPreview(file);
    setStatus("Imagen lista para detectar rostros.");
}

input.addEventListener("change", () => {
    selectFile(input.files[0]);
});

dropzone.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropzone.classList.add("dragover");
});

dropzone.addEventListener("dragleave", (event) => {
    if (!dropzone.contains(event.relatedTarget)) {
        dropzone.classList.remove("dragover");
    }
});

dropzone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropzone.classList.remove("dragover");
    selectFile(event.dataTransfer.files[0]);
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    result.classList.add("hidden");

    const file = input.files[0];
    const error = validateFile(file);
    if (error) {
        setStatus(error, true);
        return;
    }

    const data = new FormData();
    data.append("image", file);

    button.disabled = true;
    button.textContent = "Procesando...";
    setStatus("Analizando imagen...");

    try {
        const response = await fetch("/api/detect", {
            method: "POST",
            body: data
        });
        const payload = await response.json();

        if (!response.ok) {
            throw new Error(payload.error || "No se pudo procesar la imagen.");
        }

        count.textContent = `${payload.faces_detected} rostro${payload.faces_detected === 1 ? "" : "s"}`;
        resultImage.src = payload.image;
        result.classList.remove("hidden");
        setStatus("Imagen procesada correctamente.");
    } catch (error) {
        setStatus(error.message, true);
    } finally {
        button.disabled = false;
        button.textContent = "Detectar rostros";
    }
});
