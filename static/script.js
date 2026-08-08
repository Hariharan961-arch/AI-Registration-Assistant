let currentProgress = 0;

const TOTAL_STEPS = 8;

const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");
const progressBar = document.getElementById("progressBar");
const progressText = document.getElementById("progressText");
const progressPercentage =
    document.getElementById("progressPercentage");


/* =========================================
   BOOT SCREEN
========================================= */

window.addEventListener("load", function () {

    const bootScreen =
        document.getElementById("bootScreen");

    if (!bootScreen) {
        return;
    }

    // Keep boot screen for 2.8 seconds

    setTimeout(function () {

        bootScreen.style.opacity = "0";

        setTimeout(function () {

            bootScreen.remove();

            if (userInput) {
                userInput.focus();
            }

        }, 600);

    }, 2800);

});


/* =========================================
   ESCAPE HTML
========================================= */

function escapeHTML(text) {

    const div =
        document.createElement("div");

    div.textContent = text;

    return div.innerHTML;
}


/* =========================================
   ADD USER MESSAGE
========================================= */

function addUserMessage(message) {

    const element =
        document.createElement("div");

    element.className =
        "message user-message";

    element.innerHTML = `

        <div class="message-avatar">
            ◆
        </div>

        <div class="message-content">

            <div class="message-name">
                USER
            </div>

            <div class="message-text">
                ${escapeHTML(message)}
            </div>

        </div>

    `;

    chatBox.appendChild(element);

    scrollToBottom();
}


/* =========================================
   ADD BOT MESSAGE
========================================= */

function addBotMessage(message) {

    const element =
        document.createElement("div");

    element.className =
        "message bot-message";

    element.innerHTML = `

        <div class="message-avatar">
            ◈
        </div>

        <div class="message-content">

            <div class="message-name">
                CORE AI
            </div>

            <div class="message-text">
                ${message}
            </div>

        </div>

    `;

    chatBox.appendChild(element);

    scrollToBottom();
}


/* =========================================
   TYPING INDICATOR
========================================= */

function showTypingIndicator() {

    const typing =
        document.createElement("div");

    typing.id =
        "typingIndicator";

    typing.className =
        "message bot-message";

    typing.innerHTML = `

        <div class="message-avatar">
            ◈
        </div>

        <div class="message-content">

            <div class="message-name">
                CORE AI
            </div>

            <div class="message-text">
                PROCESSING
                <span class="typing-dots">
                    •••
                </span>
            </div>

        </div>

    `;

    chatBox.appendChild(typing);

    scrollToBottom();
}


/* =========================================
   REMOVE TYPING
========================================= */

function removeTypingIndicator() {

    const typing =
        document.getElementById(
            "typingIndicator"
        );

    if (typing) {
        typing.remove();
    }
}


/* =========================================
   SCROLL
========================================= */

function scrollToBottom() {

    chatBox.scrollTop =
        chatBox.scrollHeight;
}


/* =========================================
   PROGRESS
========================================= */

function updateProgress(step) {

    currentProgress = step;

    let percentage =
        Math.round(
            (step / TOTAL_STEPS) * 100
        );

    percentage =
        Math.max(
            0,
            Math.min(
                percentage,
                100
            )
        );

    progressBar.style.width =
        percentage + "%";

    progressPercentage.textContent =
        percentage + "%";


    const messages = {

        0: "SYSTEM READY",

        1: "STEP 1 / 8 • NAME",

        2: "STEP 2 / 8 • EMAIL",

        3: "STEP 3 / 8 • PHONE",

        4: "STEP 4 / 8 • COLLEGE",

        5: "STEP 5 / 8 • DEGREE",

        6: "STEP 6 / 8 • DEPARTMENT",

        7: "STEP 7 / 8 • YEAR",

        8: "STEP 8 / 8 • EXPERIENCE"

    };

    progressText.textContent =
        messages[step] ||
        "REGISTRATION IN PROGRESS";
}


/* =========================================
   SEND MESSAGE
========================================= */

async function sendMessage() {

    const message =
        userInput.value.trim();

    if (!message) {
        return;
    }

    userInput.disabled = true;

    sendButton.disabled = true;

    addUserMessage(message);

    userInput.value = "";

    showTypingIndicator();


    try {

        const response =
            await fetch("/chat", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body: JSON.stringify({
                    message: message
                })

            });


        if (!response.ok) {
            throw new Error(
                "Server returned an error"
            );
        }


        const data =
            await response.json();


        removeTypingIndicator();

        addBotMessage(
            data.reply
        );


        updateProgressFromReply(
            data.reply
        );


        if (data.success === true) {

            updateProgress(8);

            progressText.textContent =
                "REGISTRATION COMPLETE ✓";

            progressPercentage.textContent =
                "100%";

        }

    }

    catch (error) {

        console.error(
            "Chat error:",
            error
        );

        removeTypingIndicator();

        addBotMessage(
            "⚠ CONNECTION ERROR. Please try again."
        );

    }

    finally {

        userInput.disabled = false;

        sendButton.disabled = false;

        userInput.focus();

    }
}


/* =========================================
   PROGRESS DETECTION
========================================= */

function updateProgressFromReply(reply) {

    const text =
        reply.toLowerCase();


    if (
        text.includes("full name")
    ) {

        updateProgress(1);

    }

    else if (
        text.includes("email")
    ) {

        updateProgress(2);

    }

    else if (
        text.includes("phone")
    ) {

        updateProgress(3);

    }

    else if (
        text.includes("college")
    ) {

        updateProgress(4);

    }

    else if (
        text.includes("degree")
    ) {

        updateProgress(5);

    }

    else if (
        text.includes("department")
    ) {

        updateProgress(6);

    }

    else if (
        text.includes("year of study")
    ) {

        updateProgress(7);

    }

    else if (
        text.includes("programming experience")
    ) {

        updateProgress(8);

    }
}


/* =========================================
   QUICK ACTION
========================================= */

function sendQuickMessage(message) {

    userInput.value = message;

    sendMessage();

}


/* =========================================
   RESET CHAT
========================================= */

async function resetChat() {

    chatBox.innerHTML = "";

    updateProgress(0);

    userInput.disabled = true;

    sendButton.disabled = true;

    showTypingIndicator();


    try {

        const response =
            await fetch("/start", {

                method: "POST",

                headers: {
                    "Content-Type":
                        "application/json"
                }

            });


        const data =
            await response.json();


        removeTypingIndicator();

        addBotMessage(
            data.reply
        );

        updateProgress(1);

    }

    catch (error) {

        console.error(
            "Reset error:",
            error
        );

        removeTypingIndicator();

        addBotMessage(
            "⚠ Unable to initialize registration."
        );

    }

    finally {

        userInput.disabled = false;

        sendButton.disabled = false;

        userInput.focus();

    }
}


/* =========================================
   ENTER KEY
========================================= */

userInput.addEventListener(
    "keydown",
    function(event) {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            event.preventDefault();

            sendMessage();

        }

    }
);