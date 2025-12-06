window.onload = function () {
  var chatTextElements = document.querySelectorAll('.chatbot__chat p');

  chatTextElements.forEach(function (element) {
    var text = element.innerHTML;
    var urlPattern = /(https?:\/\/[^\s]+)/g;
    element.innerHTML = text.replace(urlPattern, '<span class="chat-url">$1</span>');
  });
}

const sendChatBtn = document.querySelector('#send-btn');
// const sendChatBtn = document.querySelector('.chatbot__input-box span');
const chatInput = document.querySelector('.chatbot__textarea');
const chatBox = document.querySelector('.chatbot__box');
const chatbotCloseBtn = document.querySelector('.chatbot__header span');

let userMessage;
let audio;

const inputInitHeight = chatInput.scrollHeight;
const OPENAI_API_KEY = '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';
let threadId = null;
let transcriptLanguage = '';

// ==================== GENERATE RESPONSE WITH WORD BY WORD ANIMATION ====================
const generateResponse = async (incomingChatLi) => {
  const messageElement = incomingChatLi.querySelector('p');
  console.log(userMessage);

  try {
    let assistantResponse;
    const response = await fetch('https://api.ivybears.ai/ask', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query: userMessage,
        assist_name: 'Nuno',
        lang: transcriptLanguage,
        session_id: threadId
      })
    });

    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }

    const data = await response.json();
    assistantResponse = data.answer;
    threadId = data.session_id;

    messageElement.textContent = '';

    // Split the assistantResponse into words and display them one by one
    const words = assistantResponse.split(' ');
    let wordIndex = 0;

    const displayNextWord = () => {
      if (wordIndex < words.length) {
        $(".chatbot__chat.incoming .thinking").removeClass("thinking");
        messageElement.textContent += words[wordIndex] + ' ';
        wordIndex++;
        setTimeout(displayNextWord, 100); // Adjust the delay as needed
      }

      const urlRegex = /\b(https?:\/\/[a-zA-Z0-9\-._~:/?#[\]@!$&'()*+,;=%]*[a-zA-Z0-9\-._~:/?#[\]@!$&'*+,;=%])/g;
      $('.chatbot__chat p').each(function () {
        $(this).html($(this).text().replace(urlRegex, function (url) {
          // If the URL ends with a closing parenthesis, remove it
          if (url.endsWith(')')) {
            url = url.slice(0, -1); // Remove the trailing `)`
          }
          return `<a href="${url}" class="url" target="_blank">${url}</a>`;
        }));
      });
    };

    displayNextWord();

    // Prepare the audio but do not play it automatically
    const ttsBody = buildRequestBody(assistantResponse);
    const audioBase64 = await getAudio(ttsBody);
    const audioBlob = new Blob([Uint8Array.from(atob(audioBase64), c => c.charCodeAt(0))], {
      type: "audio/wav",
    });
    const audioUrl = URL.createObjectURL(audioBlob);

    // Update audioElement and reset the state for toggling
    audioElement = new Audio(audioUrl);
    isPlaying = false; // Ensure the initial state is "not playing"

  } catch (error) {
    console.error(error);
    messageElement.classList.add('error');
    messageElement.textContent = 'Oops! Please try again!';
  } finally {
    chatBox.scrollTo(0, chatBox.scrollHeight);
  }
};


const timeout = ms => new Promise(resolve => setTimeout(resolve, ms));

const createChatElement = (message, className) => {
  const chatLi = document.createElement('li');
  chatLi.classList.add('chatbot__chat', className);
  chatLi.innerHTML = className === 'outgoing'
    ? `<p translate="no"></p>`
    : `<span><img src="https://cdn.shopify.com/s/files/1/0598/4544/3632/files/bear-chat.png?v=1731058568" class="ivybots-icon"></span> <p translate="no"></p>
    <div class="audio-toggle"> 
    <img class="sound-toggle off" src="{% static "assets/Sound off CTA.svg" alt="">
    <img class="sound-toggle on d-none" src="{% static "assets/Sound on CTA.svg" alt="">
    </div>
    `;
  chatLi.querySelector('p').textContent = message;
  return chatLi;
};

const handleChat = () => {
  userMessage = chatInput.value.trim();
  if (!userMessage) return;
  chatInput.value = '';
  chatInput.style.height = `${inputInitHeight}px`;

  // CUSTOM CALL AFTER SUBMIT
  $(".hold-to-speak.outside").addClass("op-0-1");
  $(".hold-to-speak.outside").removeClass("startVoice");
  $(".ai-chat .menu-container").addClass("menu-done");
  $(".chatbot_inner_2").removeClass("d-none");
  $(".mic-guide").removeClass("d-none");
  $(".suggestions-slider").addClass("d-none");
  $(".chatbot__box").removeClass("op-0");
  $(".back-button").removeClass("d-none");

  $('.suggestions-slider').slick('unslick');

  chatBox.appendChild(createChatElement(userMessage, 'outgoing'));
  chatBox.scrollTo(0, chatBox.scrollHeight);

  const incomingChatLi = createChatElement('Thinking', 'incoming');
  incomingChatLi.querySelector('p').classList.add('thinking');
  chatBox.appendChild(incomingChatLi);
  chatBox.scrollTo(0, chatBox.scrollHeight);
  generateResponse(incomingChatLi);
};

// Adjust textarea height based on input
chatInput.addEventListener('input', () => {
  chatInput.style.height = `${inputInitHeight}px`;
  chatInput.style.height = `${chatInput.scrollHeight}px`;
});

// ==================== Send chat on Enter key press (without Shift) on larger screens ====================
chatInput.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey && window.innerWidth > 300) {
    e.preventDefault();
    handleChat();
    $(".startVoice.on-bar").removeClass("d-none");
    $(".mic-guide").removeClass("d-none");
    $("#send-btn").addClass("d-none");
    $(".mic-container").removeClass("d-none");
  }
});


// ==================== SEND TO CHAT AND ADD ANIMATION ====================
sendChatBtn.addEventListener("click", function () {
  handleChat();
  $(".mic-container").removeClass("d-none");
  $("#send-btn").addClass("d-none");
});


// ==================== GOOGLE TTS ====================
const API_KEY = "AIzaSyBomvZuQfpnAK2ikSkQqHw6TDy7WTI74og";
const url = `https://texttospeech.googleapis.com/v1/text:synthesize?key=${API_KEY}`;


function buildRequestBody(message) {
  // Replace all instances of "IVYBEARSÂ®" with "ivy bears"
  const formattedMessage = message.replace(/IVYBEARSÂ®/g, "ivy bears");

  // Return the request body
  return {
    input: {
      text: formattedMessage, // Use the formatted message
    },
    voice: {
      languageCode: "en-US",
      name: "en-US-Journey-D",
    },
    audioConfig: {
      audioEncoding: "LINEAR16",
    },
  };
}

async function getAudio(requestBody) {
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(requestBody),
    });

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();
    console.log("Response from API:", data);

    // Return the audio content
    return data.audioContent;
  } catch (error) {
    console.error("Error calling Google Text-to-Speech API:", error);
    throw error; // Re-throw error for the caller to handle
  }
}


// ==================== CUSTOM TEST TO SPEECH PER WORD CHUNKS ====================
// Variables to manage the audio toggle state
let audioElement = null; // Stores the audio object
let isPlaying = false; // Tracks whether the audio is currently playing
let currentChatElement = null; // Track the currently clicked chat element
const audioCache = new Map(); // Cache to store preloaded audio


// Event listener for clicking on incoming chat messages
document.querySelector(".chatbot__box").addEventListener("click", async (event) => {
  const soundToggleElement = event.target.closest(".sound-toggle");

  if (soundToggleElement) {
    const chatElement = soundToggleElement.closest(".chatbot__chat.incoming");

    if (chatElement) {
      const isAlreadyListening = chatElement.classList.contains("listen-text");

      document.querySelectorAll(".chatbot__chat.incoming").forEach((element) => {
        element.classList.remove("listen-text");
        offSpeaking(element);
      });

      if (isAlreadyListening) {
        console.log("Pause speaking");

        stopAnimateSpeaking();
        playIdleAnimation();

        await pauseAudio(chatElement);
      } else {
        console.log("Start speaking");

        animateSpeaking();

        chatElement.classList.add("listen-text");
        onSpeaking(chatElement);

        const message = chatElement.querySelector("p").textContent;

        if (audioElement && currentChatElement === chatElement && isPlaying) {
          console.log("Pause speaking (same chat clicked)");
          await pauseAudio(chatElement);
        } else if (message && chatElement.classList.contains("listen-text")) {
          if (currentChatElement !== chatElement) {
            // console.log("Switching chat");

            await pauseAudio(currentChatElement);
          }
          await playChunks(message, chatElement);
        }
      }
    }
  }
});

async function pauseAudio(chatElement) {
  if (audioElement) {
    audioElement.pause();
    audioElement.currentTime = 0;
    isPlaying = false;

    if (chatElement) {
      offSpeaking(chatElement);
    }

    currentChatElement = null;

    return new Promise((resolve) => {
      audioElement.onpause = resolve;
      audioElement.dispatchEvent(new Event("pause"));
    });
  }
}

async function playChunks(message, chatElement) {
  try {
    const words = message.split(" ");
    let chunkIndex = 0;

    async function playNextChunk() {
      if (chunkIndex < words.length) {
        const chunk = words.slice(chunkIndex, chunkIndex + 10).join(" ");
        chunkIndex += 10;

        if (!audioCache.has(chunk)) {
          const requestBody = buildRequestBody(chunk);
          const audioBase64 = await getAudio(requestBody);
          const audioBlob = new Blob([Uint8Array.from(atob(audioBase64), (c) => c.charCodeAt(0))], {
            type: "audio/wav",
          });
          const audioUrl = URL.createObjectURL(audioBlob);
          audioCache.set(chunk, audioUrl);
        }

        let audioUrl = audioCache.get(chunk);

        if (audioElement) {
          await pauseAudio(currentChatElement);
        }

        audioElement = new Audio(audioUrl);
        audioElement.play();
        isPlaying = true;

        audioElement.onended = async () => {
          console.log("Chunk finished");
          isPlaying = false;
          if (chunkIndex >= words.length) {
            console.log("Done speaking");

            stopAnimateSpeaking();
            playIdleAnimation();

            chatElement.classList.remove("listen-text");
            offSpeaking(chatElement);
          } else {
            await playNextChunk();
          }

          if (chunkIndex >= words.length) {
            chatElement.classList.remove("listen-text");
            offSpeaking(chatElement);
            chatElement.classList.remove("listen-text");
            offSpeaking(chatElement);
          }
        };

        loadNextChunks(chunkIndex, words);
        onSpeaking(chatElement);
      } else {
        if (currentChatElement) {
          offSpeaking(currentChatElement);
          currentChatElement = null;
        }
      }
    }

    currentChatElement = chatElement;

    await playNextChunk();
  } catch (error) {
    console.error("Error generating or playing audio:", error);
  }
}

async function loadNextChunks(startIndex, words) {
  for (let i = startIndex; i < words.length; i += 10) {
    const chunk = words.slice(i, i + 10).join(" ");
    if (!audioCache.has(chunk)) {
      const requestBody = buildRequestBody(chunk);
      const audioBase64 = await getAudio(requestBody);
      const audioBlob = new Blob([Uint8Array.from(atob(audioBase64), (c) => c.charCodeAt(0))], {
        type: "audio/wav",
      });
      const audioUrl = URL.createObjectURL(audioBlob);
      audioCache.set(chunk, audioUrl);
    }
  }
}

function onSpeaking(chatElement) {
  chatElement.querySelector(".sound-toggle.off").classList.add("d-none");
  chatElement.querySelector(".sound-toggle.on").classList.remove("d-none");
}

function animateSpeaking() {

  stopAnimation();
  stopSpeakingAnimation();
  setTimeout(doAfterLoad1, 1);
  function doAfterLoad1() {
    stopIdleAnimation();
    playSpeakingAnimation();
  }

  setTimeout(doAfterLoad, 200);
  function doAfterLoad() {
    $('.png-frame-ai.intro').addClass("d-none");
    $('.png-frame-ai.idle').addClass("d-none");
    $('.png-frame-ai.speaking').removeClass("d-none");

  }
}

function offSpeaking(element) {
  element.querySelector(".sound-toggle.off").classList.remove("d-none");
  element.querySelector(".sound-toggle.on").classList.add("d-none");
}

function stopAnimateSpeaking() {
  stopSpeakingAnimation();
  $('.png-frame-ai.intro').addClass("d-none");
  $('.png-frame-ai.idle').removeClass("d-none");
  $('.png-frame-ai.speaking').addClass("d-none");

  $(".sound-toggle.off").removeClass("d-none");
  $(".sound-toggle.on").addClass("d-none");
}

async function stopAllSpeech() {
  if (audioElement) {
    audioElement.pause();
    audioElement.currentTime = 0;
    isPlaying = false;

    if (currentChatElement) {
      offSpeaking(currentChatElement);
      currentChatElement = null;
    }

    document.querySelectorAll(".chatbot__chat").forEach((element) => element.classList.remove("listen-text"));

    return new Promise((resolve) => {
      audioElement.onpause = resolve;
      audioElement.dispatchEvent(new Event("pause"));
    });
  }
}



// ==================== WHEN THE TEXTAREA IS FOCUSED OR HAVE CONTENT ====================
const textarea = document.querySelector('.chatbot__textarea');
// Function to handle the textarea content
function checkTextareaContent() {
  if (textarea.value.trim() === '') {
    $(".mic-container").removeClass("d-none");
    $(".mic-guide").removeClass("d-none");
    $("#send-btn").addClass("d-none");

  } else {
    $(".mic-container").addClass("d-none");
    $(".mic-guide").addClass("d-none");
    $("#send-btn").removeClass("d-none");
    $(".chatbot_inner_2").removeClass("d-none");
  }
}
// Add an event listener to check the content when the user types
textarea.addEventListener('input', checkTextareaContent);


// ==================== VOICE TIMER ====================
let timerInterval;
let seconds = 0;
const timerDisplay = $('.timer-seconds');

const updateTimer = () => {
  seconds++;
  const minutes = Math.floor(seconds / 60);
  const displaySeconds = seconds % 60;
  timerDisplay.text(`${minutes}:${displaySeconds < 10 ? '0' : ''}${displaySeconds}`);
};

function startVoiceTimer() {
  if (!timerInterval) {
    timerInterval = setInterval(updateTimer, 1000);

  }
  $(".voice-timer").removeClass("d-none");

  $(".mic-container").addClass("recording");
  $(".startRecord").addClass("d-none");
  $(".stopRecord").removeClass("d-none");

  $("#startRecord").addClass("d-none");
  $("#stopRecord").removeClass("d-none");

  $(".startRecord.outside").addClass("scale-bigger");
  $(".stopRecord.outside").addClass("scale-bigger");

  $(".voice-timer p:first-child").text("Speaking...");
  $(".voice-timer .timer-seconds").removeClass("d-none");

  $(".stopRecord.on-bar").addClass("loading");
  $(".stopRecord.outside").addClass("loading-bigger");

  stopAnimation();
  stopSpeakingAnimation();
  stopAllSpeech();
  setTimeout(doAfterLoad, 200);

  if ($('.png-frame-ai.idle').hasClass("d-none")) {
    playIdleAnimation();
  }

  else {

  }

  $(".sound-toggle.off").removeClass("d-none");
  $(".sound-toggle.on").addClass("d-none");
  function doAfterLoad() {
    $('.png-frame-ai.intro').addClass("d-none");
    $('.png-frame-ai.speaking').addClass("d-none");
    $('.png-frame-ai.idle').removeClass("d-none");
  }
}

function stopVoiceTimer() {
  clearInterval(timerInterval);
  timerInterval = null;
  seconds = 0;
  timerDisplay.text('0:00');
  $(".voice-timer").addClass("d-none");

  $(".mic-container").removeClass("recording");
  $(".startRecord").removeClass("d-none");
  $(".stopRecord").addClass("d-none");

  $(".startRecord.outside").removeClass("scale-bigger");
  $(".stopRecord.outside").removeClass("scale-bigger");

}

function loadingTranscript() {
  $(".stopRecord.on-bar").removeClass("loading");
  $(".stopRecord.outside").removeClass("loading-bigger");
  $(".voice-timer p:first-child").html("<span class='loading-ellipsis'>Loading</span>");
  $(".voice-timer .timer-seconds").addClass("d-none");
}

//==================== Check if the browser supports the Web Speech API ====================
const startVoiceButton = document.querySelectorAll('.startVoice');
var recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
recognition.continuous = true;
recognition.interimResults = false;
recognition.maxAlternatives = 1;
recognition.lang = 'en-US';


//STT

const handleVoice = (message) => {
  if (!message) return;
  userMessage = message;

  chatInput.value = '';
  chatInput.style.height = `${inputInitHeight}px`;

  chatBox.appendChild(createChatElement(message, 'outgoing'));
  chatBox.scrollTo(0, chatBox.scrollHeight);

  const incomingChatLi = createChatElement('Thinking...', 'incoming');
  chatBox.appendChild(incomingChatLi);
  chatBox.scrollTo(0, chatBox.scrollHeight);
  generateResponse(incomingChatLi);
};


let mediaRecorder;
let audioChunks = [];

async function transcribeAudio(audioBlob) {
  const formData = new FormData();
  const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
  formData.append('model', 'whisper-1'); // Use 'whisper-1' model

  if (isIOS) {
    try {
      // If iOS, convert MP4 to WebM using convertToWebm function
      const webmBlob = await convertToWebm(audioBlob); // Assuming convertToWebm returns a WebM blob

      // Append the converted WebM file to FormData
      formData.append('file', webmBlob, 'audio.webm'); // Upload as WebM
    } catch (error) {
      alert(`Error: ${error.message}`);
      console.error('Error converting MP3 to WebM:', error);
      return;
    }
  } else {
    // If not iOS, upload directly as WebM (assuming it's already WebM)
    formData.append('file', audioBlob, 'audio.webm'); // Upload as WebM
  }


  try {
    const response = await fetch('https://api.openai.com/v1/audio/transcriptions', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${OPENAI_API_KEY}`
      },
      body: formData
    });

    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }

    const data = await response.json();
    console.log('Transcription:', data.text);
    // return data.text;
    chatInput.value = data.text;
    $("#send-btn").trigger("click");
  } catch (error) {
    console.error('Error transcribing audio:', error);
  }
}

// Helper function for converting MP3 to WebM (you need to define this conversion logic)
async function convertToWebm(audioBlob) {
  // Assuming you have a function that converts audioBlob (MP3) to WebM
  // Using the Node.js server or Web API (like FFmpeg or a conversion API)

  // Example using an external API or local function that returns a WebM blob
  const formData = new FormData();
  formData.append('file', audioBlob);

  // Call your own backend or a service like FFmpeg or any file conversion service
  const response = await fetch('https://api.ivybears-arr.com/convert-to-webm', {
    method: 'POST',
    body: formData
  });

  if (!response.ok) {
    throw new Error('Failed to convert to WebM');
  }

  const webmBlob = await response.blob(); // Assuming it returns the WebM blob
  return webmBlob;
}

document.querySelectorAll(".startRecord").forEach((element) => {
  element.addEventListener("click", async () => {
    console.log('recorder routine start');
    startVoiceTimer();

    // Check for iOS Safari compatibility
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;

    let stream;
    try {
      if (isIOS) {
        console.log('iOS detected');
        // iOS Safari: Use simple getUserMedia without AudioContext
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      } else {
        // For other browsers (Android, desktop), use getUserMedia directly
        stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      }

      // Create MediaRecorder with different MIME type depending on browser support
      const mimeType = isIOS ? 'audio/mp4' : 'audio/webm'; // Default to 'audio/mpeg' for iOS
      mediaRecorder = new MediaRecorder(stream, { mimeType: mimeType });
      let audioChunks = [];

      // Collect audio data
      mediaRecorder.ondataavailable = (event) => {
        audioChunks.push(event.data);
      };

      // Handle the stop event of MediaRecorder
      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunks, { type: mimeType });

        // Directly upload as WebM or MP4 depending on the browser
        const transcription = await transcribeAudio(audioBlob);
        handleVoice(transcription);
      };

      // Start recording
      mediaRecorder.start();
      console.log('recorder started', mediaRecorder);
    } catch (error) {
      console.error("Error initializing the recorder:", error);
      alert(`Error: ${error.message}`);
    }
  });
});

// Stop Recording and Send to API
document.querySelectorAll(".stopRecord").forEach((element) => {
  element.addEventListener("click", async () => {
    try {
      mediaRecorder.stop();
    } catch (error) {
      alert(`Error: ${error.message}`);
    }
    console.log('recorder stop');
    stopVoiceTimer();
  });
});

