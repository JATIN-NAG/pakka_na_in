(function () {
  var slip = document.getElementById("summary-speaker");
  if (!slip || !window.speechSynthesis) return;

  function speakSummary() {
    window.speechSynthesis.cancel();
    var utterance = new SpeechSynthesisUtterance(slip.dataset.summary || "");
    utterance.lang = slip.dataset.language || "en-IN";
    utterance.rate = 0.95;
    window.speechSynthesis.speak(utterance);
  }

  slip.addEventListener("click", speakSummary);
  slip.addEventListener("keydown", function (event) {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      speakSummary();
    }
  });

  if (window.sessionStorage.getItem("pakkaAutoSpeak") === "1") {
    window.sessionStorage.removeItem("pakkaAutoSpeak");
    window.setTimeout(speakSummary, 450);
  }
})();
