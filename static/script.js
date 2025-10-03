const button = document.getElementById("analyze");
  const textarea = document.getElementById("sentence");
  const resultBox = document.getElementById("result");

  button.addEventListener("click", async () => {
    const sentence = textarea.value.trim();

    if (!sentence) {
      resultBox.innerHTML = "<p style='color:red;'>⚠️ Please enter some text.</p>";
      textarea.focus(); 
      return;
    }

    try {
      const response = await fetch("/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sentence }),
      });

      const data = await response.json();

      if (data.error) {
        resultBox.innerHTML = `<p style="color:red;">${data.error}</p>`;
      } else {
        resultBox.innerHTML = `
          <p><strong>Sentiment:</strong> ${data.sentiment}</p>
          <p><strong>Confidence:</strong> ${(data.score * 100).toFixed(2)}%</p>
        `;
      }

      textarea.value = "";
      textarea.focus();

    } catch (err) {
      resultBox.innerHTML = `<p style="color:red;">⚠️ Something went wrong. Please try again.</p>`;
      console.error(err);
      textarea.focus();
    }
  });