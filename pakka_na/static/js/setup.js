(function () {
  var addButton = document.getElementById("add-field");
  var list = document.getElementById("field-list");

  if (addButton && list) {
    addButton.addEventListener("click", function () {
      var index = list.querySelectorAll(".field-row").length;
      var row = document.createElement("div");
      row.className = "field-row";
      row.innerHTML =
        '<input name="field_label" placeholder="New detail" aria-label="Field name" autofocus>' +
        '<label class="required-toggle">' +
        '<input type="checkbox" name="required_field" value="' + index + '">' +
        "<span>Required</span></label>";
      list.appendChild(row);
      row.querySelector("input").focus();
    });
  }

  var dictate = document.getElementById("setup-dictate");
  var target = document.getElementById("profession-input");
  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!dictate || !target) return;

  if (!Recognition) {
    dictate.textContent = "Voice input works best in Chrome";
    dictate.disabled = true;
    return;
  }

  var recognition = new Recognition();
  recognition.lang = "en-IN";
  recognition.interimResults = true;
  recognition.continuous = false;
  var base = "";

  dictate.addEventListener("click", function () {
    base = target.value.trim();
    recognition.start();
  });

  recognition.onstart = function () {
    dictate.textContent = "Listening…";
  };

  recognition.onresult = function (event) {
    var finalText = "";
    var interim = "";
    for (var i = event.resultIndex; i < event.results.length; i += 1) {
      if (event.results[i].isFinal) finalText += event.results[i][0].transcript + " ";
      else interim += event.results[i][0].transcript;
    }
    if (finalText) base = (base + " " + finalText).trim();
    target.value = (base + " " + interim).trim();
  };

  recognition.onend = function () {
    dictate.textContent = "Speak this instead";
  };
})();
