document.getElementById('uploadForm').addEventListener('submit', async (e) => {
    e.preventDefault(); // Prevent default form submission

    const formData = new FormData(document.getElementById('uploadForm'));
    const loader = document.getElementById('loader');
    const result = document.getElementById('result');
    const plateNumber = document.getElementById('plateNumber');
    const owner = document.getElementById('owner');
    const vehicleModel = document.getElementById('vehicleModel');
    const registrationDate = document.getElementById('registrationDate');
    const error = document.getElementById('error');

    loader.style.display = 'block'; // Show loader

    try {
        const response = await fetch('/detect_plate', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        console.log(data); // Add this to debug the response

        if (data.error) {
            result.style.display = 'none';
            error.textContent = data.error;
        } else {
            result.style.display = 'block';
            plateNumber.textContent = data.plate_number;
            owner.textContent = data.owner;
            vehicleModel.textContent = data.vehicle_model;
            registrationDate.textContent = data.registration_date;
            error.textContent = '';
        }
    } catch (err) {
        console.error('Error:', err);
        result.style.display = 'none';
        error.textContent = 'An error occurred while processing the image.';
    } finally {
        loader.style.display = 'none'; // Hide loader
    }
});



// Array of names to cycle through
const names = ["Vehicles", "Drivers", "License Plates", "ALPR Systems", "Traffic Control"];
let currentIndex = 0;
const dynamicTextElement = document.getElementById("dynamic-text");

// Function to update the text with a smooth transition
function changeText() {
    // Fade out effect
    dynamicTextElement.style.opacity = 0;

    setTimeout(() => {
        // Update the text to the next name
        currentIndex = (currentIndex + 1) % names.length;
        dynamicTextElement.textContent = names[currentIndex];

        // Fade in effect
        dynamicTextElement.style.opacity = 1;
    }, 500); // Wait 500ms for the transition
}

// Call the changeText function every 3 seconds
setInterval(changeText, 3000);
