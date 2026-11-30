(function () {
  var app = document.getElementById("capture-app");
  if (!app) return;

  var textarea = document.getElementById("transcript");
  var toggle = document.getElementById("voice-toggle");
  var label = document.getElementById("voice-label");
  var status = document.getElementById("voice-status");
  var saveState = document.getElementById("save-state");
  var note = document.getElementById("listening-note");
  var reviewLink = document.getElementById("review-link");
  var newForm = document.getElementById("new-pakka-form");
  var toast = document.getElementById("pakka-toast");
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var listeningRequested = false;
  var hasListened = false;
  var recognition = null;
  var committedText = textarea.value.trim();
  var saveTimer = null;
  var redirecting = false;

  function csrfToken() {
    var match = document.cookie.match(/(?:^|; )csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  function doublePakka(text) {
    var tail = text.toLowerCase().replace(/[^a-z\s]/g, " ").replace(/\s+/g, " ").slice(-260);
    var matches = tail.match(/\bpak+a(?:\s+na)?\b/g) || [];
    var lastIndex = Math.max(tail.lastIndexOf("pakka"), tail.lastIndexOf("pakka na"));
    return matches.length >= 2 && lastIndex >= tail.length - 48;
  }

  function setSaving(copy) {
    saveState.textContent = copy;
  }

  async function saveTranscript(agreed) {
    setSaving("Saving…");
    try {
      var response = await fetch(app.dataset.saveUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": csrfToken()
        },
        body: JSON.stringify({
          transcript: textarea.value.trim(),
          agreed: Boolean(agreed)
        })
      });
      if (!response.ok) throw new Error("Save failed");
      var payload = await response.json();
      setSaving("Saved");
      return payload;
    } catch (error) {
      setSaving("Not saved · retry");
      return { saved: false };
    }
  }

  function scheduleSave() {
    window.clearTimeout(saveTimer);
    saveTimer = window.setTimeout(function () {
      saveTranscript(doublePakka(textarea.value));
    }, 600);
  }

  function setListening(value) {
    toggle.classList.toggle("listening", value);
    status.classList.toggle("listening", value);
    note.hidden = !value;
    status.textContent = value ? "Listening" : "Paused";
    label.textContent = value ? "Pause" : (hasListened ? "Resume" : "Talk");
  }

  async function finishWithPakka() {
    if (redirecting) return;
    redirecting = true;
    listeningRequested = false;
    if (recognition) recognition.stop();
    toast.hidden = false;
    await saveTranscript(true);
    window.sessionStorage.setItem("pakkaAutoSpeak", "1");
    window.setTimeout(function () {
      window.location.href = app.dataset.reviewUrl;
    }, 650);
  }

  if (Recognition) {
    recognition = new Recognition();
    recognition.lang = app.dataset.language || "en-IN";
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onstart = function () {
      hasListened = true;
      committedText = textarea.value.trim();
      setListening(true);
    };

    recognition.onresult = function (event) {
      var interim = "";
      for (var i = event.resultIndex; i < event.results.length; i += 1) {
        var words = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          committedText = (committedText + " " + words).trim();
        } else {
          interim += words;
        }
      }
      textarea.value = (committedText + " " + interim).trim();
      scheduleSave();
      if (doublePakka(committedText)) finishWithPakka();
    };

    recognition.onerror = function (event) {
      if (event.error === "not-allowed") {
        status.textContent = "Type instead";
        label.textContent = "Type";
        textarea.focus();
      }
      listeningRequested = false;
      setListening(false);
    };

    recognition.onend = function () {
      setListening(false);
      saveTranscript(doublePakka(textarea.value));
      if (listeningRequested && !redirecting) {
        try { recognition.start(); } catch (error) { listeningRequested = false; }
      }
    };
  } else {
    status.textContent = "Type instead";
    label.textContent = "Type";
  }

  toggle.addEventListener("click", function () {
    if (!recognition) {
      textarea.focus();
      return;
    }
    if (listeningRequested) {
      listeningRequested = false;
      recognition.stop();
      return;
    }
    listeningRequested = true;
    try {
      recognition.start();
    } catch (error) {
      listeningRequested = false;
    }
  });

  textarea.addEventListener("input", function () {
    committedText = textarea.value.trim();
    scheduleSave();
  });

  reviewLink.addEventListener("click", async function (event) {
    event.preventDefault();
    listeningRequested = false;
    if (recognition) {
      try { recognition.stop(); } catch (error) { /* already stopped */ }
    }
    await saveTranscript(doublePakka(textarea.value));
    window.sessionStorage.setItem("pakkaAutoSpeak", "1");
    window.location.href = reviewLink.href;
  });

  newForm.addEventListener("submit", async function (event) {
    if (newForm.dataset.ready === "1") return;
    event.preventDefault();
    listeningRequested = false;
    if (recognition) {
      try { recognition.stop(); } catch (error) { /* already stopped */ }
    }
    await saveTranscript(doublePakka(textarea.value));
    newForm.dataset.ready = "1";
    newForm.submit();
  });
})();
