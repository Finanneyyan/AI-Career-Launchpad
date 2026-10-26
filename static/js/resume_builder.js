document.addEventListener("DOMContentLoaded", function () {

    // Add Education
    const addEducationButton = document.getElementById("add-education");

    if (addEducationButton) {

        addEducationButton.addEventListener("click", function () {

            const educationSection = document.getElementById("education");
            const firstEducation = educationSection.querySelector(".rb-repeat-item");

            const newEducation = firstEducation.cloneNode(true);

            newEducation.querySelectorAll("input").forEach(function (input) {
                input.value = "";
            });

            educationSection.insertBefore(
                newEducation,
                addEducationButton
            );

        });

    }


    // Add Project
    const addProjectButton = document.getElementById("add-project");

    if (addProjectButton) {

        addProjectButton.addEventListener("click", function () {

            const projectSection = document.getElementById("projects");
            const firstProject = projectSection.querySelector(".rb-repeat-item");

            const newProject = firstProject.cloneNode(true);

            newProject.querySelectorAll("input, textarea").forEach(function (field) {
                field.value = "";
            });

            projectSection.insertBefore(
                newProject,
                addProjectButton
            );

        });

    }
// Add Certification
const addCertificationButton =
    document.getElementById("add-certification");

if (addCertificationButton) {

    addCertificationButton.addEventListener("click", function () {

        const certificationSection =
            document.getElementById("certifications");

        const firstCertification =
            certificationSection.querySelector(".rb-repeat-item");

        const newCertification =
            firstCertification.cloneNode(true);

        newCertification.querySelectorAll("input").forEach(function (field) {
            field.value = "";
        });

        certificationSection.insertBefore(
            newCertification,
            addCertificationButton
        );

    });

}
// Remove Education
const educationSection = document.getElementById("education");

if (educationSection) {

    educationSection.addEventListener("click", function (event) {

        if (event.target.classList.contains("remove-row")) {

            const educationItem =
                event.target.closest(".rb-repeat-item");

            const educationItems =
                educationSection.querySelectorAll(".rb-repeat-item");

            if (educationItems.length > 1) {
                educationItem.remove();
            }

        }

    });

}
// Remove Project
const projectSection = document.getElementById("projects");

if (projectSection) {

    projectSection.addEventListener("click", function (event) {

        if (event.target.classList.contains("remove-row")) {

            const projectItem =
                event.target.closest(".rb-repeat-item");

            const projectItems =
                projectSection.querySelectorAll(".rb-repeat-item");

            if (projectItems.length > 1) {
                projectItem.remove();
            }

        }

    });

}
// Remove Certification
const certificationSection =
    document.getElementById("certifications");

if (certificationSection) {

    certificationSection.addEventListener("click", function (event) {

        if (event.target.classList.contains("remove-row")) {

            const certificationItem =
                event.target.closest(".rb-repeat-item");

            const certificationItems =
                certificationSection.querySelectorAll(".rb-repeat-item");

            if (certificationItems.length > 1) {
                certificationItem.remove();
            }

        }

    });

}
// Skills Tag System
const skillsInput = document.getElementById("skills_input");
const skillsChipBox = document.getElementById("skills-chip-box");
const technicalSkills = document.getElementById("technical_skills");

if (skillsInput && skillsChipBox && technicalSkills) {

    skillsInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            event.preventDefault();

            const skill = skillsInput.value.trim();

            if (skill === "") {
                return;
            }

            const chip = document.createElement("span");

            chip.className = "chip";

            chip.innerHTML = `
                ${skill}
                <button type="button" aria-label="Remove">
                    &times;
                </button>
            `;

            skillsChipBox.insertBefore(chip, skillsInput);

            skillsInput.value = "";

            updateSkills();

        }

    });


    skillsChipBox.addEventListener("click", function (event) {

        if (event.target.tagName === "BUTTON") {

            event.target.parentElement.remove();

            updateSkills();

        }

    });


    function updateSkills() {

        const chips =
            skillsChipBox.querySelectorAll(".chip");

        const skillList = [];

        chips.forEach(function (chip) {

            skillList.push(
                chip.firstChild.textContent.trim()
            );

        });

        technicalSkills.value = skillList.join(",");

    }

}
// Areas of Interest Tag System
const interestsInput = document.getElementById("interests_input");
const interestsChipBox = document.getElementById("interests-chip-box");
const areasOfInterest = document.getElementById("areas_of_interest");

if (interestsInput && interestsChipBox && areasOfInterest) {

    interestsInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            event.preventDefault();

            const interest = interestsInput.value.trim();

            if (interest === "") {
                return;
            }

            const chip = document.createElement("span");

            chip.className = "chip";

            chip.innerHTML = `
                ${interest}
                <button type="button" aria-label="Remove">
                    &times;
                </button>
            `;

            interestsChipBox.insertBefore(
                chip,
                interestsInput
            );

            interestsInput.value = "";

            updateInterests();
        }

    });


    interestsChipBox.addEventListener("click", function (event) {

        if (event.target.tagName === "BUTTON") {

            event.target.parentElement.remove();

            updateInterests();
        }

    });


    function updateInterests() {

        const chips =
            interestsChipBox.querySelectorAll(".chip");

        const interestList = [];

        chips.forEach(function (chip) {

            interestList.push(
                chip.firstChild.textContent.trim()
            );

        });

        areasOfInterest.value =
            interestList.join(",");

    }

}
// Load saved resume
const loadResumeButton = document.getElementById("load-resume-btn");

if (loadResumeButton) {

    loadResumeButton.addEventListener("click", async function () {

        const response = await fetch("/my-resume");
        const resume = await response.json();

        const resumeIdField = document.getElementById("resume_id");

if (resumeIdField) {
    resumeIdField.value = String(resume.id);
    console.log("Loaded Resume ID:", resumeIdField.value);
}

        document.querySelector('[name="full_name"]').value = resume.full_name || "";
        document.querySelector('[name="email"]').value = resume.email || "";
        document.querySelector('[name="phone"]').value = resume.phone || "";
        document.querySelector('[name="location"]').value = resume.location || "";
        document.querySelector('[name="linkedin"]').value = resume.linkedin || "";
        document.querySelector('[name="github"]').value = resume.github || "";

        document.querySelector('[name="career_objective"]').value =
            resume.career_objective || "";
        // Load Education
if (resume.education) {

    const education = JSON.parse(resume.education);

    const educationSection =
        document.getElementById("education");

    const addEducationButton =
        document.getElementById("add-education");

    // Remove existing education rows
    educationSection
        .querySelectorAll(".rb-repeat-item")
        .forEach(function (row) {
            row.remove();
        });

    education.forEach(function (edu) {

        const row = document.createElement("div");

        row.className = "rb-repeat-item";

        row.innerHTML = `
            <button type="button" class="remove-row">
                Remove
            </button>

            <div class="rb-grid">

                <div class="field">
                    <label>Degree / Course</label>
                    <input type="text"
                           name="degree[]"
                           value="${edu.degree || ""}">
                </div>

                <div class="field">
                    <label>Institution</label>
                    <input type="text"
                           name="institution[]"
                           value="${edu.institution || ""}">
                </div>

                <div class="field">
                    <label>Year of passing</label>
                    <input type="text"
                           name="edu_year[]"
                           value="${edu.year || ""}">
                </div>

                <div class="field">
                    <label>CGPA / Percentage</label>
                    <input type="text"
                           name="edu_score[]"
                           value="${edu.cgpa || ""}">
                </div>

            </div>
        `;

        educationSection.insertBefore(
            row,
            addEducationButton
        );
    });
} 
    // Load Technical Skills
if (resume.technical_skills) {

    const skills = resume.technical_skills
        .split(",")
        .map(skill => skill.trim())
        .filter(skill => skill);

    const skillsBox =
        document.getElementById("skills-chip-box");

    const skillsInput =
        document.getElementById("skills_input");

    const technicalSkills =
        document.getElementById("technical_skills");

    // Remove existing skill chips
    skillsBox
        .querySelectorAll(".chip")
        .forEach(chip => chip.remove());

    skills.forEach(function (skill) {

        const chip =
            document.createElement("span");

        chip.className = "chip";

        chip.innerHTML =
            `${skill} <button type="button" aria-label="Remove">&times;</button>`;

        skillsBox.insertBefore(
            chip,
            skillsInput
        );
    });

    technicalSkills.value =
        skills.join(",");
}


// Load Areas of Interest
if (resume.areas_of_interest) {

    const interests = resume.areas_of_interest
        .split(",")
        .map(interest => interest.trim())
        .filter(interest => interest);

    const interestsBox =
        document.getElementById("interests-chip-box");

    const interestsInput =
        document.getElementById("interests_input");

    const areasOfInterest =
        document.getElementById("areas_of_interest");

    // Remove existing interest chips
    interestsBox
        .querySelectorAll(".chip")
        .forEach(chip => chip.remove());

    interests.forEach(function (interest) {

        const chip =
            document.createElement("span");

        chip.className = "chip";

        chip.innerHTML =
            `${interest} <button type="button" aria-label="Remove">&times;</button>`;

        interestsBox.insertBefore(
            chip,
            interestsInput
        );
    });

    areasOfInterest.value =
        interests.join(",");
}   
    // Load Projects
if (resume.projects) {

    const projects = JSON.parse(resume.projects);

    const projectsSection =
        document.getElementById("projects");

    const addProjectButton =
        document.getElementById("add-project");

    projectsSection
        .querySelectorAll(".rb-repeat-item")
        .forEach(function (row) {
            row.remove();
        });

    projects.forEach(function (project) {

        const row = document.createElement("div");

        row.className = "rb-repeat-item";

        row.innerHTML = `
            <button type="button" class="remove-row">
                Remove
            </button>

            <div class="rb-grid">

                <div class="field full">
                    <label>Project title</label>
                    <input type="text"
                           name="project_title[]"
                           value="${project.title || ""}">
                </div>

                <div class="field full">
                    <label>Description</label>
                    <textarea name="project_desc[]">${project.description || ""}</textarea>
                </div>

                <div class="field">
                    <label>Tech stack</label>
                    <input type="text"
                           name="project_tech[]"
                           value="${project.tech || ""}">
                </div>

            </div>
        `;

        projectsSection.insertBefore(
            row,
            addProjectButton
        );
    });
}


// Load Certifications
if (resume.certifications) {

    const certifications =
        JSON.parse(resume.certifications);

    const certificationSection =
        document.getElementById("certifications");

    const addCertificationButton =
        document.getElementById("add-certification");

    certificationSection
        .querySelectorAll(".rb-repeat-item")
        .forEach(function (row) {
            row.remove();
        });

    certifications.forEach(function (certification) {

        const row = document.createElement("div");

        row.className = "rb-repeat-item";

        row.innerHTML = `
            <button type="button" class="remove-row">
                Remove
            </button>

            <div class="rb-grid">

                <div class="field">
                    <label>Certification name</label>
                    <input type="text"
                           name="cert_name[]"
                           value="${certification}">
                </div>

            </div>
        `;

        certificationSection.insertBefore(
            row,
            addCertificationButton
        );
    });
}            
        alert("Saved resume loaded successfully.");
    });
}
// Update existing resume
const resumeForm = document.querySelector("form");

if (resumeForm) {

    resumeForm.addEventListener("submit", async function (event) {

        const resumeId =
            document.getElementById("resume_id").value;

        // Saved resume ഇല്ലെങ്കിൽ normal Generate Resume
        if (!resumeId) {
            return;
        }

        // New row create ചെയ്യുന്നത് തടയുന്നു
        event.preventDefault();

        const formData =
            new FormData(resumeForm);

        try {

            const response =
                await fetch("/update-resume", {
                    method: "POST",
                    body: formData
                });

            const result =
                await response.json();

            if (result.success) {

                alert(
                    "Resume updated successfully."
                );

                window.location.href =
                "/my-resume";

            } else {

                alert(
                    result.message ||
                    "Unable to update resume."
                );
            }

        } catch (error) {

            console.error(error);

            alert(
                "Error updating resume."
            );
        }
    });
}
});