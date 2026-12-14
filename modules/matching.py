
def normalize_skills(skills):
    cleaned_skills = set()

    for skill in skills:
        skill = skill.strip().lower()

        if skill:
            cleaned_skills.add(skill)

    return cleaned_skills


def find_matches(current_user, all_users):

    current_known = normalize_skills(current_user["know"])
    current_wanted = normalize_skills(current_user["want"])

    matches = []

    for user in all_users:

        if user["email"] == current_user["email"]:
            continue

        other_known = normalize_skills(user["know"])
        other_wanted = normalize_skills(user["want"])

        skills_to_learn = current_wanted.intersection(other_known)
        skills_to_teach = current_known.intersection(other_wanted)

        if current_wanted:
            learn_score = len(skills_to_learn) / len(current_wanted) * 50
        else:
            learn_score = 0

        if other_wanted:
            teach_score = len(skills_to_teach) / len(other_wanted) * 50
        else:
            teach_score = 0

        score = round(learn_score + teach_score)

        if score > 0:
            result = user.copy()

            result["compatibility_score"] = score
            result["skills_to_learn"] = sorted(skills_to_learn)
            result["skills_to_teach"] = sorted(skills_to_teach)

            matches.append(result)

    matches.sort(
        key=lambda user: user["compatibility_score"],
        reverse=True
    )

    return matches
