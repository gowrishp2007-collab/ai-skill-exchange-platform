
def create_roadmap(wanted_skills):

    roadmap = {}

    for skill in wanted_skills:

        skill = skill.strip().title()

        roadmap[skill] = [
            f"Step 1: Learn the basics of {skill}",
            f"Step 2: Practice basic {skill} exercises",
            f"Step 3: Build a small {skill} project",
            f"Step 4: Complete a practical {skill} project"
        ]

    return roadmap


def show_roadmap(roadmap):

    for skill, steps in roadmap.items():

        print(f"\nLearning Roadmap: {skill}")

        for step in steps:
            print(step)
