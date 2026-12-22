WP8 - Branch and Bound | Group 13, Case 13

Final submission contents:
- WP8_Case13_Report_Final.docx and WP8_Case13_Report_Final.pdf
- wp8_case13_branch_and_bound.py
- figures/WP8_Digital_Branch_and_Bound_Tree.png
- figures/WP8_Handwritten_First_Two_Levels.png

The report contains the mathematical formulation, LP relaxation, full
branch-and-bound tree, optimal integer solution, feasibility checks,
integrality-gap calculation, rounding comparison, conclusion, and handwritten
tree evidence. Figure 8.1 is the clean digital supplementary diagram; Figure
8.2 is the handwritten photo.

Requirements: Python 3 and PuLP 2.9.0.

Install the documented dependency and run the script from the submission
folder:

    py -m pip install "pulp==2.9.0"
    py wp8_case13_branch_and_bound.py

The script solves the root LP relaxation, all listed LP node subproblems, and
the full integer model. Objective values are in thousand EGP.
