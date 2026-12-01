"""Browser-native voice dictation rendered through Streamlit."""

import streamlit.components.v1 as components


def render_voice_dictation() -> None:
    """Add a microphone button that fills the Streamlit chat input.

    The browser's Web Speech API transcribes speech on the client. This adds no
    Python dependency and does not upload an audio recording through the app.
    """
    components.html(
        """
        <style>
          body { margin: 0; font-family: sans-serif; }
          button { padding: 8px 12px; border: 1px solid #475569; border-radius: 7px;
                   background: #0f172a; color: #fff; font-weight: 600; cursor: pointer; }
          button:disabled { opacity: .65; cursor: not-allowed; }
          #status { margin-left: 8px; color: #475569; font-size: .85rem; }
        </style>
        <button id="dictate" type="button">🎙 Dictate question</button>
        <span id="status">Press the microphone, then speak.</span>
        <script>
          const button = document.getElementById('dictate');
          const status = document.getElementById('status');
          const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

          function writeTranscript(transcript) {
            const input = window.parent.document.querySelector(
              '[data-testid="stChatInputTextArea"] textarea'
            );
            if (!input) {
              status.textContent = 'The chat field is not ready. Try again.';
              return;
            }
            const setter = Object.getOwnPropertyDescriptor(
              window.parent.HTMLTextAreaElement.prototype, 'value'
            ).set;
            setter.call(input, transcript);
            input.dispatchEvent(new window.parent.Event('input', { bubbles: true }));
            input.focus();
            status.textContent = 'Dictation added. Review it and press Enter to send.';
          }

          if (!Recognition) {
            button.disabled = true;
            status.textContent = 'Voice dictation needs Chrome or Edge.';
          } else {
            const recognition = new Recognition();
            recognition.lang = navigator.language || 'en-US';
            recognition.interimResults = false;
            recognition.maxAlternatives = 1;

            button.addEventListener('click', () => {
              button.disabled = true;
              status.textContent = 'Listening…';
              try { recognition.start(); }
              catch (_) { button.disabled = false; }
            });
            recognition.onresult = event => writeTranscript(event.results[0][0].transcript);
            recognition.onerror = event => {
              status.textContent = event.error === 'not-allowed'
                ? 'Allow microphone access in your browser, then try again.'
                : 'Dictation could not start. Please try again.';
            };
            recognition.onend = () => { button.disabled = false; };
          }
        </script>
        """,
        height=48,
    )
