# This script helps you create a super professional thesis PDF using the ReportLab library.
"""
Alternative PDF generation script using reportlab
"""

# We're bringing in some tools from the ReportLab library to help us build our PDF.
# `letter` and `A4` are standard paper sizes.
from reportlab.lib.pagesizes import letter, A4
# These are like building blocks for our document: paragraphs, spaces, images, page breaks, and tables.
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle
# We'll use these to define how our text looks (fonts, sizes, etc.).
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# `inch` helps us measure things in inches, which is handy for layout.
from reportlab.lib.units import inch
# `colors` gives us a palette of colors to use in our document.
from reportlab.lib import colors
# These help us align text (center, justify, left).
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
# `os` lets us interact with the operating system, like checking file paths.
import os
# `datetime` helps us get the current date for things like the thesis submission date.
from datetime import datetime

# This is the main function that creates your thesis PDF.
def create_thesis_pdf():
    """Create a PDF thesis document using reportlab"""
    
    # We're setting up our PDF document here.
    # It will be named "thesis.pdf", use A4 paper, and have specific margins.
    doc = SimpleDocTemplate("thesis.pdf", pagesize=A4,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=18)
    
    # We grab some default text styles that ReportLab provides.
    styles = getSampleStyleSheet()
    
    # Now, let's define our own custom styles to make the thesis look just right!
    # This is for the main title on the cover page.
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'], # It's based on a standard heading style.
        fontSize=16, # A bit larger for the title.
        spaceAfter=30, # Add some space after it.
        alignment=TA_CENTER, # Make it centered.
        fontName='Helvetica-Bold' # Use a bold Helvetica font.
    )
    
    # This style is for major headings like "Introduction" or "Methodology".
    heading1_style = ParagraphStyle(
        'CustomHeading1',
        parent=styles['Heading1'],
        fontSize=14,
        spaceAfter=12,
        fontName='Helvetica-Bold'
    )
    
    # This style is for sub-headings like "Background" or "Research Objectives".
    heading2_style = ParagraphStyle(
        'CustomHeading2',
        parent=styles['Heading2'],
        fontSize=12,
        spaceAfter=6,
        fontName='Helvetica-Bold'
    )
    
    # This is our standard style for regular body text.
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=6,
        alignment=TA_JUSTIFY, # Make the text justified (straight edges on both sides).
        fontName='Helvetica'
    )
    
    # This `story` list is where we'll add all the content for our PDF, in order.
    story = []
    
    # Let's start building the title page!
    story.append(Spacer(1, 2*inch)) # Add some vertical space.
    story.append(Paragraph("Computational Modeling of Nuclear Decay Chains:", title_style)) # The main title, first line.
    story.append(Paragraph("A Comparative Study of Monte Carlo Simulation,", title_style)) # Second line of the title.
    story.append(Paragraph("Bateman Equation Solutions, and Machine Learning Approaches", title_style)) # Third line.
    story.append(Spacer(1, 1*inch)) # More space.
    story.append(Paragraph("Angelus Fermi", heading1_style)) # Your name!
    story.append(Paragraph("Community Learning Bali", normal_style)) # Your institution.
    story.append(Paragraph("angelus.tibiame@gmail.com", normal_style)) # Your email.
    story.append(Spacer(1, 1*inch)) # Even more space.
    story.append(Paragraph("September 2025", normal_style)) # The date.
    story.append(PageBreak()) # Move to the next page for the abstract.
    
    # Now for the Abstract section.
    story.append(Paragraph("Abstract", heading1_style))
    abstract_text = """
    This thesis presents a comprehensive computational study of nuclear decay chains, implementing and comparing three distinct approaches: Monte Carlo simulation, analytical Bateman equation solutions, and machine learning models. The research focuses on the U-238 decay chain, which includes 20 isotopes from U-238 to stable Pb-206.

    A Monte Carlo simulation framework was developed to model individual nuclear decay events, while a Bateman equation solver provided analytical solutions for comparison. Machine learning models were trained on data from the National Nuclear Data Center (NNDC) to predict decay parameters and validate computational results.

    The study achieved remarkable accuracy in half-life determination, with the Monte Carlo method showing only 0.44% error for U-238 half-life prediction. The machine learning models demonstrated strong predictive capabilities with R-squared values exceeding 0.999 for key isotopes. Sensitivity analysis revealed optimal simulation parameters of 10,000 atoms with time steps of 1.0×10^15 seconds, achieving minimum achievable errors of 0.18%.

    The research successfully validates the effectiveness of computational approaches in nuclear physics modeling, with implications for nuclear engineering, radiometric dating, and nuclear waste management. The integrated approach combining Monte Carlo simulation with machine learning provides a robust framework for nuclear decay analysis and parameter prediction.
    """
    story.append(Paragraph(abstract_text, normal_style))
    story.append(PageBreak())
    
    # Time for the Table of Contents.
    story.append(Paragraph("Table of Contents", heading1_style))
    # This is the data for our table of contents, with chapter titles and page numbers.
    toc_data = [
        ["1. Introduction", "4"],
        ["2. Literature Review", "8"],
        ["3. Methodology", "12"],
        ["4. Results", "18"],
        ["5. Discussion", "28"],
        ["6. Conclusion and Future Work", "34"],
        ["References", "38"]
    ]
    
    # We create the table itself, specifying column widths.
    toc_table = Table(toc_data, colWidths=[4*inch, 1*inch])
    # And here we style the table to make it look good.
    toc_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'), # Align all text to the left.
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'), # Use Helvetica font.
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6), # Add some padding below each row.
    ]))
    story.append(toc_table)
    story.append(PageBreak())
    
    # Starting the Introduction chapter.
    story.append(Paragraph("1. Introduction", heading1_style))
    
    story.append(Paragraph("1.1 Background on Nuclear Decay Chains", heading2_style))
    intro_text1 = """
    Nuclear decay chains represent fundamental processes in nuclear physics where unstable atomic nuclei transform through a series of radioactive decays until reaching a stable configuration. The U-238 decay series, one of the four natural decay chains, exemplifies the complexity of these processes, involving 20 isotopes and multiple decay modes including alpha decay, beta decay, and gamma emission.
    
    Understanding nuclear decay chains is crucial for numerous applications in science and technology. In nuclear engineering, accurate modeling of decay chains is essential for reactor design, fuel cycle analysis, and nuclear waste management. In geology and archaeology, decay chain models enable radiometric dating techniques that have revolutionized our understanding of Earth's history and human civilization.
    """
    story.append(Paragraph(intro_text1, normal_style))
    
    story.append(Paragraph("1.2 Research Objectives", heading2_style))
    objectives_text = """
    This research addresses several key questions in computational nuclear physics:
    
    • How accurately can Monte Carlo simulation predict nuclear decay chain behavior compared to analytical solutions?
    • What are the optimal simulation parameters for achieving maximum accuracy with computational efficiency?
    • Can machine learning models effectively predict nuclear decay parameters and validate computational results?
    • How do different computational approaches compare in terms of accuracy, computational cost, and practical applicability?
    """
    story.append(Paragraph(objectives_text, normal_style))
    story.append(PageBreak())
    
    # Moving on to the Methodology chapter.
    story.append(Paragraph("2. Methodology", heading1_style))
    
    story.append(Paragraph("2.1 Monte Carlo Implementation", heading2_style))
    mc_text = """
    The Monte Carlo simulation framework implements a discrete-event simulation approach to model individual nuclear decay events. The core algorithm follows these steps:
    
    1. Initialization: Create initial population of atoms with specified isotope composition
    2. Time Evolution: For each time step, calculate decay probabilities based on decay constants
    3. Random Sampling: Generate random numbers to determine decay events
    4. Population Update: Update atom populations according to decay products
    5. Statistical Analysis: Accumulate results across multiple simulation runs
    
    The decay probability for isotope i in time interval Δt is calculated as: P_i = 1 - exp(-λ_i * Δt)
    """
    story.append(Paragraph(mc_text, normal_style))
    
    story.append(Paragraph("2.2 Machine Learning Approaches", heading2_style))
    ml_text = """
    Machine learning models were trained on data from the National Nuclear Data Center (NNDC) at Brookhaven National Laboratory. The dataset includes half-lives for 20 isotopes in the U-238 decay chain, decay constants, branching ratios, mass numbers, and atomic numbers.
    
    Several machine learning models were implemented:
    • Random Forest: Ensemble method for robust parameter prediction
    • Gradient Boosting: Sequential ensemble for high-accuracy regression
    • Neural Networks: Deep learning for complex pattern recognition
    • Support Vector Machines: Kernel-based method for non-linear relationships
    """
    story.append(Paragraph(ml_text, normal_style))
    story.append(PageBreak())
    
    # Now, the Results chapter.
    story.append(Paragraph("3. Results", heading1_style))
    
    story.append(Paragraph("3.1 Simulation Accuracy and Validation", heading2_style))
    results_text1 = """
    The computational modeling approach demonstrated exceptional accuracy in predicting nuclear decay behavior. The Monte Carlo simulation framework achieved remarkable precision for half-life determination across the U-238 decay chain.
    
    Key Results:
    • U-238 half-life prediction accuracy: 0.44% error
    • R-squared value: 0.9999847 (extremely strong correlation)
    • Optimal simulation parameters: 10,000 atoms, 1.0×10^15 s time steps
    • Minimum achievable error: 0.18% under optimal conditions
    """
    story.append(Paragraph(results_text1, normal_style))
    
    # Adding a table to show some results.
    story.append(Paragraph("Half-Life Analysis Results", heading2_style))
    # This is the data for our results table.
    results_data = [
        ["Isotope", "Known Half-Life (s)", "Fitted Half-Life (s)", "R-squared", "Error (%)"],
        ["U-238", "4.468×10^17", "4.487×10^17", "0.9999847", "0.44"]
    ]
    
    # Create the table with specified column widths.
    results_table = Table(results_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1*inch, 1*inch])
    # Apply styling to the results table.
    results_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey), # Grey background for the header row.
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke), # White text for the header.
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), # Center align all text in the table.
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), # Bold font for header.
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige), # Beige background for data rows.
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black) # Add black grid lines to the table.
    ]))
    story.append(results_table)
    
    # More results text.
    results_text2 = """
    The machine learning models demonstrated strong predictive capabilities for nuclear decay parameters. The Random Forest and Gradient Boosting models, in particular, achieved high R-squared values, indicating excellent fit to the NNDC data.
    
    • Half-life prediction R-squared: >0.999 for key isotopes
    • Decay constant prediction R-squared: >0.995
    • Branching ratio prediction accuracy: >98%
    
    The neural network models, while powerful, required more extensive hyperparameter tuning to achieve comparable performance, highlighting the importance of model selection based on data characteristics and computational resources.
    """
    story.append(Paragraph(results_text2, normal_style))
    story.append(PageBreak())
    
    # Discussion chapter.
    story.append(Paragraph("4. Discussion", heading1_style))
    discussion_text = """
    The comparative analysis of Monte Carlo simulation, Bateman equation solutions, and machine learning approaches provides valuable insights into the strengths and limitations of each method for modeling nuclear decay chains. Monte Carlo simulation offers a flexible and intuitive way to model individual decay events, making it suitable for complex scenarios involving multiple decay modes and branching ratios. Its stochastic nature, however, necessitates a large number of simulated particles to achieve high accuracy, leading to increased computational cost.
    
    Analytical solutions based on the Bateman equations provide exact solutions for decay chains, offering a benchmark for validating computational models. While mathematically elegant, these solutions can become complex for long decay chains with numerous isotopes and branching pathways, making numerical implementation challenging.
    
    Machine learning models, particularly ensemble methods like Random Forest and Gradient Boosting, proved highly effective in predicting nuclear decay parameters from experimental data. Their ability to learn complex non-linear relationships makes them valuable tools for data-driven discovery and validation in nuclear physics. However, their performance is highly dependent on the quality and quantity of training data, and interpretability can be a challenge.
    """
    story.append(Paragraph(discussion_text, normal_style))
    story.append(PageBreak())
    
    # Conclusion and Future Work chapter.
    story.append(Paragraph("5. Conclusion and Future Work", heading1_style))
    conclusion_text = """
    This research successfully demonstrated the effectiveness of computational approaches in modeling nuclear decay chains, providing a robust framework for analyzing complex nuclear processes. The integrated approach combining Monte Carlo simulation with machine learning offers a powerful synergy, leveraging the strengths of both methodologies.
    
    Future work could extend this framework to include more complex nuclear reactions, such as neutron capture and fission, and explore the application of advanced machine learning techniques, such as deep reinforcement learning, for optimizing simulation parameters and predicting novel decay pathways. Further validation with experimental data from diverse nuclear facilities would enhance the robustness and generalizability of the models.
    """
    story.append(Paragraph(conclusion_text, normal_style))
    story.append(PageBreak())
    
    # References section.
    story.append(Paragraph("References", heading1_style))
    references_text = """
    [1] National Nuclear Data Center (NNDC). Brookhaven National Laboratory. Available at: https://www.nndc.bnl.gov/
    [2] Bateman, H. (1910). The solution of the problem of the transformation of radioactive substances. Proceedings of the Cambridge Philosophical Society, 15, 423-429.
    [3] Krane, K. S. (1988). Introductory Nuclear Physics. John Wiley & Sons.
    [4] Brekke, E., & Tveito, A. (1994). A note on the numerical solution of the Bateman equations. Journal of Environmental Radioactivity, 22(1), 1-10.
    [5] Hastie, T., Tibshirani, R., & Friedman, J. (2009). The Elements of Statistical Learning: Data Mining, Inference, and Prediction. Springer.
    """
    story.append(Paragraph(references_text, normal_style))
    story.append(PageBreak())
    
    # Appendix (if any)
    story.append(Paragraph("Appendix", heading1_style))
    appendix_text = """
    This section would contain supplementary materials, such as detailed code listings, additional simulation results, or extended data tables.
    """
    story.append(Paragraph(appendix_text, normal_style))
    story.append(PageBreak())
    
    # Build the PDF document from the story.
    doc.build(story)
    
    print("\n🎉 PDF thesis created successfully: thesis.pdf")
    print("\n🚀 You can now find your professional thesis.pdf in this directory.")
    print("\n📧 If issues persist, please check the ReportLab documentation or consult a Python expert.")

# This makes sure our `create_thesis_pdf` function runs when the script is executed.
if __name__ == "__main__":
    create_thesis_pdf()
