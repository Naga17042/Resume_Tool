import json
import os
import uuid
from datetime import datetime


CONFIG_FILE = "config.json"
DATA_FILE = "resumes.json"


def load_config():
    if not os.path.exists(CONFIG_FILE):
        return {"max_resumes": 10}

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as config_file:
            data = json.load(config_file)
        if "max_resumes" in data and isinstance(data["max_resumes"], int):
            return data
    except (json.JSONDecodeError, OSError):
        pass

    return {"max_resumes": 10}


def save_config(config):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as config_file:
            json.dump(config, config_file, indent=2)
        print("Config saved.")
    except OSError as error:
        print(f"Failed to save config: {error}")


def load_resumes():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as data_file:
            return json.load(data_file)
    except (json.JSONDecodeError, OSError) as error:
        print(f"Could not load resumes: {error}")
        return []


def save_resumes(resumes):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as data_file:
            json.dump(resumes, data_file, indent=2)
        print("Resumes saved.")
    except OSError as error:
        print(f"Failed to save resumes: {error}")


def prompt_resume_data():
    print("Enter resume details. Leave blank to cancel.")
    name = input("Full name: ").strip()
    if not name:
        print("Cancelled.")
        return None

    role = input("Role/title: ").strip()
    years_exp = input("Years of experience: ").strip()
    location = input("Location: ").strip()
    skills_text = input(
        "Skills (comma separated, example: Python, SQL, Communication): "
    ).strip()
    summary = input("Short summary: ").strip()

    try:
        years_exp_value = float(years_exp)
    except ValueError:
        print("Years of experience must be a number.")
        return None

    skills = [skill.strip() for skill in skills_text.split(",") if skill.strip()]

    resume = {
        "id": generate_resume_id(),
        "name": name,
        "role": role,
        "years_experience": years_exp_value,
        "location": location,
        "skills": skills,
        "summary": summary,
        "last_updated": datetime.now().strftime("%Y-%m-%d"),
    }

    return resume


def generate_resume_id():
    return str(uuid.uuid4())[:8]


def validate_resume(resume):
    required_fields = [
        "id",
        "name",
        "role",
        "years_experience",
        "location",
        "skills",
        "last_updated",
    ]

    for field in required_fields:
        if field not in resume:
            print(f"Resume is missing required field: {field}")
            return False

    if not resume["name"]:
        print("Name cannot be empty.")
        return False

    if not isinstance(resume["skills"], list):
        print("Skills must be a list.")
        return False

    return True


def list_resumes(resumes):
    if not resumes:
        print("No resumes stored.")
        return

    print("\nStored resumes:")
    for index, resume in enumerate(resumes, start=1):
        skills_text = ", ".join(resume.get("skills", []))
        print(
            f"{index}. ID: {resume['id']} | Name: {resume.get('name', 'N/A')} | "
            f"Role: {resume.get('role', 'N/A')} | Years: {resume.get('years_experience', 'N/A')} | "
            f"Skills: {skills_text}"
        )
    print()


def find_resume(resumes, search_term):
    for resume in resumes:
        if resume.get("id") == search_term:
            return resume
        if resume.get("name", "").lower() == search_term.lower():
            return resume
    if search_term.isdigit():
        index = int(search_term) - 1
        if 0 <= index < len(resumes):
            return resumes[index]
    return None


def show_resume(resume):
    if not resume:
        print("Resume not found.")
        return

    print("\nResume details:")
    for key, value in resume.items():
        if key == "skills":
            print(f"{key}: {', '.join(value)}")
        else:
            print(f"{key}: {value}")
    print()


def search_resumes(resumes):
    skill_filter = input("Filter by skill (leave blank to skip): ").strip()
    min_years_text = input("Minimum years of experience (leave blank to skip): ").strip()
    location_filter = input("Filter by location (leave blank to skip): ").strip()
    updated_after = input("Updated after YYYY-MM-DD (leave blank to skip): ").strip()

    filtered = resumes

    if skill_filter:
        filtered = [
            resume
            for resume in filtered
            if skill_filter.lower() in [skill.lower() for skill in resume.get("skills", [])]
        ]

    if min_years_text:
        try:
            min_years = float(min_years_text)
            filtered = [
                resume
                for resume in filtered
                if float(resume.get("years_experience", 0)) >= min_years
            ]
        except ValueError:
            print("Minimum years must be a number.")
            return

    if location_filter:
        filtered = [
            resume
            for resume in filtered
            if resume.get("location", "").lower() == location_filter.lower()
        ]

    if updated_after:
        try:
            threshold = datetime.strptime(updated_after, "%Y-%m-%d")
            filtered = [
                resume
                for resume in filtered
                if datetime.strptime(resume.get("last_updated", "1970-01-01"), "%Y-%m-%d")
                >= threshold
            ]
        except ValueError:
            print("Date must be in YYYY-MM-DD format.")
            return

    list_resumes(filtered)


def update_resume(resumes):
    search_term = input("Enter resume ID, name, or number to update: ").strip()
    resume = find_resume(resumes, search_term)
    if not resume:
        print("Resume not found.")
        return

    print("Leave fields blank to keep current value.")
    new_name = input(f"Name [{resume.get('name')}]: ").strip()
    new_role = input(f"Role [{resume.get('role')}]: ").strip()
    new_years = input(f"Years of experience [{resume.get('years_experience')}]: ").strip()
    new_location = input(f"Location [{resume.get('location')}]: ").strip()
    new_skills = input(
        "Skills (comma separated) leave blank to keep current: "
    ).strip()
    new_summary = input(f"Summary [{resume.get('summary', '')}]: ").strip()

    if new_name:
        resume["name"] = new_name
    if new_role:
        resume["role"] = new_role
    if new_years:
        try:
            resume["years_experience"] = float(new_years)
        except ValueError:
            print("Years of experience not updated (must be a number).")
    if new_location:
        resume["location"] = new_location
    if new_skills:
        resume["skills"] = [skill.strip() for skill in new_skills.split(",") if skill.strip()]
    if new_summary:
        resume["summary"] = new_summary

    resume["last_updated"] = datetime.now().strftime("%Y-%m-%d")
    save_resumes(resumes)
    print("Resume updated.")


def delete_resume(resumes):
    search_term = input("Enter resume ID, name, or number to delete: ").strip()
    resume = find_resume(resumes, search_term)
    if not resume:
        print("Resume not found.")
        return

    confirm = input(f"Delete resume for {resume.get('name')}? (yes/no): ").strip().lower()
    if confirm == "yes":
        resumes.remove(resume)
        save_resumes(resumes)
        print("Resume deleted.")
    else:
        print("Deletion cancelled.")


def export_resume(resumes):
    search_term = input("Enter resume ID, name, or number to export: ").strip()
    resume = find_resume(resumes, search_term)
    if not resume:
        print("Resume not found.")
        return

    export_choice = input("Export format (json/csv): ").strip().lower()
    if export_choice == "json":
        filename = f"resume_{resume['id']}.json"
        try:
            with open(filename, "w", encoding="utf-8") as export_file:
                json.dump(resume, export_file, indent=2)
            print(f"Resume exported to {filename}")
        except OSError as error:
            print(f"Export failed: {error}")
    elif export_choice == "csv":
        filename = f"resume_{resume['id']}.csv"
        try:
            with open(filename, "w", encoding="utf-8") as export_file:
                headers = [
                    "id",
                    "name",
                    "role",
                    "years_experience",
                    "location",
                    "skills",
                    "summary",
                    "last_updated",
                ]
                export_file.write(",".join(headers) + "\n")
                row = [
                    str(resume.get(header, ""))
                    if header != "skills"
                    else "|".join(resume.get("skills", []))
                    for header in headers
                ]
                export_file.write(",".join(row) + "\n")
            print(f"Resume exported to {filename}")
        except OSError as error:
            print(f"Export failed: {error}")
    else:
        print("Unknown format. Use json or csv.")


def export_all_resumes(resumes):
    if not resumes:
        print("No resumes to export.")
        return

    format_choice = input("Export all to (jsonl/csv): ").strip().lower()
    if format_choice == "jsonl":
        filename = "resumes_export.jsonl"
        try:
            with open(filename, "w", encoding="utf-8") as export_file:
                for resume in resumes:
                    export_file.write(json.dumps(resume) + "\n")
            print(f"All resumes exported to {filename}")
        except OSError as error:
            print(f"Export failed: {error}")
    elif format_choice == "csv":
        filename = "resumes_export.csv"
        try:
            with open(filename, "w", encoding="utf-8") as export_file:
                headers = [
                    "id",
                    "name",
                    "role",
                    "years_experience",
                    "location",
                    "skills",
                    "summary",
                    "last_updated",
                ]
                export_file.write(",".join(headers) + "\n")
                for resume in resumes:
                    row = [
                        str(resume.get(header, ""))
                        if header != "skills"
                        else "|".join(resume.get("skills", []))
                        for header in headers
                    ]
                    export_file.write(",".join(row) + "\n")
            print(f"All resumes exported to {filename}")
        except OSError as error:
            print(f"Export failed: {error}")
    else:
        print("Unknown format. Use jsonl or csv.")


def add_resume_flow(resumes, config):
    if len(resumes) >= config.get("max_resumes", 10):
        print("Maximum number of resumes reached. Update config to allow more.")
        return

    resume = prompt_resume_data()
    if resume and validate_resume(resume):
        resumes.append(resume)
        save_resumes(resumes)
        print("Resume added.")


def configure_max_resumes(config):
    new_limit = input("Enter new maximum number of resumes: ").strip()
    if not new_limit.isdigit():
        print("Please enter a valid number.")
        return

    config["max_resumes"] = int(new_limit)
    save_config(config)


def show_menu():
    print("\nResume Tool Menu")
    print("1. List resumes")
    print("2. Add resume")
    print("3. View resume")
    print("4. Search resumes")
    print("5. Update resume")
    print("6. Delete resume")
    print("7. Export a resume")
    print("8. Export all resumes")
    print("9. Set max resumes")
    print("0. Quit")


def main():
    config = load_config()
    resumes = load_resumes()

    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            list_resumes(resumes)
        elif choice == "2":
            add_resume_flow(resumes, config)
        elif choice == "3":
            search_term = input("Enter resume ID, name, or number: ").strip()
            show_resume(find_resume(resumes, search_term))
        elif choice == "4":
            search_resumes(resumes)
        elif choice == "5":
            update_resume(resumes)
        elif choice == "6":
            delete_resume(resumes)
        elif choice == "7":
            export_resume(resumes)
        elif choice == "8":
            export_all_resumes(resumes)
        elif choice == "9":
            configure_max_resumes(config)
        elif choice == "0":
            save_resumes(resumes)
            print("Goodbye!")
            break
        else:
            print("Unknown option. Please try again.")


if __name__ == "__main__":
    main()
