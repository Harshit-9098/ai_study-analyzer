const studyForm = document.getElementById("studyForm");
const resultDiv = document.getElementById("result");
const generateBtn = document.getElementById("generateBtn");

studyForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const topic = document.getElementById("topic").value.trim();
    const task = document.getElementById("task").value;
    const language = document.getElementById("language").value;
    const difficulty = document.getElementById("difficulty").value;
    const number = Number(document.getElementById("number").value);

    if (!topic) {
        resultDiv.textContent = "Please enter a topic.";
        return;
    }

    generateBtn.disabled = true;
    generateBtn.textContent = "Generating...";
    resultDiv.textContent = "SmartStudy AI is generating your content. Please wait...";

    try {
        const response = await fetch("/api/generate", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                topic: topic,
                task: task,
                language: language,
                difficulty: difficulty,
                number: number
            })
        });

        const responseText = await response.text();

        let data;

        try {
            data = JSON.parse(responseText);
        } catch {
            console.error("Server returned:", responseText);
            throw new Error(
                "Server returned HTML instead of JSON. Check app.py and Flask terminal."
            );
        }

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }

        resultDiv.textContent = data.result || "No content received.";

    } catch (error) {
        console.error(error);
        resultDiv.textContent = "Error: " + error.message;

    } finally {
        generateBtn.disabled = false;
        generateBtn.textContent = "Generate with AI";
    }
});
