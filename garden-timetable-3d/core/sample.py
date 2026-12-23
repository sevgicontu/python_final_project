"""The example weekly timetable."""

from core.models import Course

# Minutes after midnight. Used only when creating a new timetable.
SAMPLE_COURSES = (
    Course(None, 0, "Algorithms", "CS 301", 540, 630, "Engineering 204", "Dr. Reed", "Graphs and shortest paths", (145, 102, 194), "foxglove"),
    Course(None, 0, "Database Systems", "CS 305", 660, 780, "Science 305", "Prof. Rivera", "Relational queries", (211, 102, 139), "cosmos"),
    Course(None, 0, "Project Architecture", "CS 401", 840, 990, "Studio 12", "Dr. Chen", "Design workshop", (224, 159, 56), "dahlia"),
    Course(None, 1, "Discrete Mathematics", "MATH 210", 540, 645, "Hall 101", "Dr. Morgan", "Combinatorics", (91, 158, 189), "iris"),
    Course(None, 1, "Human Computer Interaction", "CS 320", 690, 810, "Studio 8", "Prof. Park", "Prototyping", (209, 112, 146), "cosmos"),
    Course(None, 2, "Operating Systems", "CS 310", 570, 690, "Engineering 110", "Dr. Silva", "Scheduling", (139, 112, 188), "foxglove"),
    Course(None, 2, "Linear Algebra", "MATH 220", 780, 885, "Hall 203", "Dr. Morgan", "Eigenvectors", (83, 158, 132), "iris"),
    Course(None, 3, "Computer Networks", "CS 330", 540, 660, "Engineering 204", "Dr. Reed", "Routing", (83, 151, 190), "iris"),
    Course(None, 3, "Software Design", "CS 340", 750, 870, "Studio 12", "Dr. Chen", "Design patterns", (224, 159, 56), "dahlia"),
    Course(None, 4, "Research Seminar", "CS 410", 600, 690, "Library 2", "Prof. Rivera", "Paper discussion", (211, 102, 139), "cosmos"),
)
