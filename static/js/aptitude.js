// ============================================
// TIMER
// ============================================

let timeLeft = 10 * 60;

const timerElement = document.createElement('div');
timerElement.className = 'assessment-timer';
timerElement.textContent = '10:00';

document.querySelector('.assessment-header').appendChild(timerElement);

let timer = setInterval(updateTimer, 1000);

function updateTimer() {
    const minutes = Math.floor(timeLeft / 60);
    const seconds = timeLeft % 60;

    timerElement.textContent =
        `${minutes}:${seconds.toString().padStart(2, '0')}`;

    if (timeLeft <= 0) {
        clearInterval(timer);
        finishAssessment();
        alert("Time is up! Assessment completed.");
        return;
    }

    timeLeft--;
}


// ============================================
// QUESTIONS
// ============================================

const questionCard = document.querySelector('.question-card');

const questions = [
    {
        question: "What is 40% of 250?",
        options: ["90", "100", "110", "120"],
        answer: "100"
    },
    {
        question: "Divide 600 among three people in the ratio 2:3:5. What is the largest share?",
        options: ["200", "250", "300", "350"],
        answer: "300"
    },
    {
        question: "A can complete a work in 10 days and B can complete the same work in 15 days. How many days will they take to complete the work together?",
        options: ["5 days", "6 days", "7 days", "8 days"],
        answer: "6 days"
    },
    {
        question: "A car travels at a speed of 60 km/h for 2.5 hours. What distance does it cover?",
        options: ["120 km", "135 km", "150 km", "165 km"],
        answer: "150 km"
    },
    {
        question: "Find the Simple Interest on Rs. 2000 at 5% per annum for 3 years.",
        options: ["Rs. 250", "Rs. 300", "Rs. 350", "Rs. 400"],
        answer: "Rs. 300"
    },
    {
        question: "A shopkeeper buys an item for Rs. 500 and sells it for Rs. 600. What is his profit percentage?",
        options: ["15%", "20%", "25%", "30%"],
        answer: "20%"
    },
    {
        question: "Find the next number in the series: 2, 4, 8, 16, ?",
        options: ["24", "28", "30", "32"],
        answer: "32"
    },
    {
        question: "What is the average of 10, 20, 30, 40, and 50?",
        options: ["25", "30", "35", "40"],
        answer: "30"
    },
    {
        question: "If 2x + 5 = 15, what is the value of x?",
        options: ["3", "4", "5", "6"],
        answer: "5"
    },
    {
        question: "Which of the following does not belong with the others?",
        options: ["Apple", "Banana", "Carrot", "Mango"],
        answer: "Carrot"
    }
];


// ============================================
// VARIABLES
// ============================================

let currentQuestion = 0;
let score = 0;
let wrongAnswers = 0;
let resultSaving = false;
function updateProgress() {
    const progressFill = document.querySelector('#progressFill');

    if (progressFill) {
        const progressPercentage =
            ((currentQuestion + 1) / questions.length) * 100;

        progressFill.style.width = `${progressPercentage}%`;
    }
}


// ============================================
// SHOW QUESTION
// ============================================

function showQuestion() {

    const question = questions[currentQuestion];
    updateProgress();
   

    questionCard.innerHTML = `
        <div class="question-number">
            Question ${currentQuestion + 1} of ${questions.length}
        </div>

        <h2>
            ${question.question}
        </h2>

        <div class="options">

            ${question.options.map(option => `
                <label>
                    <input type="radio" name="answer" value="${option}">
                    ${option}
                </label>
            `).join('')}

        </div>

        <button class="primary-btn" id="nextButton">
            ${currentQuestion === questions.length - 1
                ? "Finish Assessment"
                : "Next Question"}
        </button>
    `;

    const newButton = document.querySelector('#nextButton');

    newButton.addEventListener('click', nextQuestion);
}


// ============================================
// NEXT QUESTION
// ============================================

function nextQuestion() {

    const selectedAnswer = questionCard.querySelector(
        'input[name="answer"]:checked'
    );

    if (!selectedAnswer) {
        alert("Please select an answer.");
        return;
    }

    if (selectedAnswer.value === questions[currentQuestion].answer) {
    score++;
} else {
    wrongAnswers++;
}

    if (currentQuestion < questions.length - 1) {

        currentQuestion++;

        showQuestion();

    } else {

        finishAssessment();

    }
}


// ============================================
// FINISH ASSESSMENT
// ============================================
async function finishAssessment() {

    if (resultSaving) return;
    resultSaving = true;

    clearInterval(timer);

    const percentage = (score / questions.length) * 100;

    try {
        const response = await fetch('/save-aptitude-result', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                score: score,
                total_questions: questions.length,
                percentage: percentage,
                correct_answers: score,
                wrong_answers: wrongAnswers
            })
        });

        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(data.message || data.error || 'Result saving failed');
        }

        console.log('Result saved successfully:', data);

    } catch (error) {
        console.error('Database Save Error:', error);
        alert('Your result could not be saved. Please check the terminal.');
        resultSaving = false;
        return;
    }

    let performance;
    let performanceMessage;

    if (score >= 8) {
        performance = "Excellent 🌟";
        performanceMessage = "Outstanding performance! You are well prepared.";
    } else if (score >= 6) {
        performance = "Good 👍";
        performanceMessage = "Good job! Keep practicing to improve further.";
    } else if (score >= 4) {
        performance = "Average 📈";
        performanceMessage = "You have a good start. More practice will help.";
    } else {
        performance = "Needs Improvement 💪";
        performanceMessage = "Keep practicing regularly and improve your basics.";
    }

    questionCard.innerHTML = `
        <div class="result-card">
            <h1>🎉 Assessment Completed!</h1>
            <p>Your Score: <strong>${score} / ${questions.length}</strong></p>
            <p>Percentage: <strong>${percentage}%</strong></p>
            <p>Correct Answers: <strong>${score}</strong></p>
            <p>Wrong Answers: <strong>${wrongAnswers}</strong></p>
            <p>Performance: <strong>${performance}</strong></p>
            <p>${performanceMessage}</p>
            <p>Thank you for completing the assessment.</p>

            <p style="color:green;">Result saved successfully!</p>

            <button class="primary-btn" id="retakeButton">
                Retake Assessment
            </button>

            <button class="primary-btn" id="dashboardButton">
                Back to Dashboard
            </button>
        </div>
    `;

    document.querySelector('#retakeButton')
        .addEventListener('click', retakeAssessment);

    document.querySelector('#dashboardButton')
        .addEventListener('click', function () {
            window.location.href = '/dashboard';
        });
}


    function retakeAssessment() {
    location.reload();
    }


// ============================================
// START ASSESSMENT
// ============================================

showQuestion();
