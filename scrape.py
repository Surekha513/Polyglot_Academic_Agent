import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, quote

# ==============================================================================
# STATIC HISTORICAL DATA & IMPORTANT LINKS
# ==============================================================================

vignannirula_history_data = """
=============================================== Vignan's Nirula College History & Overview ===========================================

# Basic Profile & Origin
- Full name: Vignan’s Nirula Institute of Technology & Science for Women (VNITSW)
- Location: Guntur, Andhra Pradesh.
- Type: All-women’s technical college.
- Established: 2008 under the aegis of Lavu Educational Society.
- Campus Size: Approximately 5.25 acres.
- Approvals & Affiliation: Approved by AICTE, affiliated with Jawaharlal Nehru Technological University, Kakinada (JNTUK).

# Courses & Departments
- Undergraduate (B.Tech): Computer Science & Engineering, Information Technology, Electronics & Communication Engineering, Electrical & Electronics Engineering, Data Science, Artificial Intelligence & Machine Learning.
- Postgraduate (PG): M.Tech and MBA.
- Admissions: 70% via AP EAMCET (or equivalent) and 30% under management quota (Category B). Accepts JEE Main, AP PGECET, GATE, and AP ICET for relevant courses.

# Infrastructure & Facilities
- Facilities: Laboratories, computer centers, library, hostels (accommodating ~800 students), and an auditorium (seating ~250).
- Transport: The college has a fleet of 20 buses for transportation.

# Important Links & Resources
- Placement Statistics PDF: https://vignannirula.org/placements/stat.pdf
- Governing Body Image: https://vignannirula.org/images/gbdy.png
- Admission Procedure PDF: https://vignannirula.org/ADMPROCESS1.pdf
- Bus Transportation Image: https://vignannirula.org/images/transport1.png
- Admissions Documents Page: https://vignannirula.org/acregu.php
"""

vignanlara_history_data = """
=============================================== Vignan's Lara College History & Overview ===========================================

# Overview
- Full name: Vignan’s Lara Institute of Technology & Science (VLITS)
- Established: 2007
- Type: Private engineering college
- Affiliation: Jawaharlal Nehru Technological University, Kakinada (JNTUK)
- Approvals and accreditations: Approved by AICTE, NBA accredited, NAAC A+ Grade, UGC 2(f) recognition.
- Location: Vadlamudi, Chebrolu Mandal, Guntur District, Andhra Pradesh.

# Founding & Vision
- Founder: Dr. Lavu Rathaiah, who is also involved in other Vignan institutions.
- Vision: To provide quality technical education on par with global standards.

# Admissions, Fees & Regulations
- Admission: Primarily through the EAMCET state entrance exam (Category A, 70% seats) and management quota (Category B, 30% seats).
- Eligibility: Intermediate (12th grade) with Physics, Chemistry, and Maths.

# Placements
- Placement highlights: Many students have been placed in top companies like Amazon, Microsoft, and IBM.

# Important Links & Resources
- Campus Recruiters Image: https://vignanlara.org/images/logo/clogos.jpg
"""

# ==============================================================================
# VIGNAN NIRULA COLLEGE URLS
# ==============================================================================
vignannirula_urls_data = [
    {"heading": "About Vignan's Nirula Institute of Technology & Science for Women", "url": "https://vignannirula.org/about-us", "extract_type": "p_li_ol"},
    {"heading": "VNITSW Chairman Information", "url": "https://vignannirula.org/chairman.php", "extract_type": "div", "class": "chairman-info"},
    {"heading": "VNITSW CSE Branch Students 2022-2026 Batch", "url": "https://vignannirula.org/students/cse?batch=2022-2026", "extract_type": "table"},
    {"heading": "VNITSW ECE Branch Students 2022-2026 Batch", "url": "https://vignannirula.org/students/ece?batch=2022-2026", "extract_type": "table"},
    {"heading": "VNITSW CSE Faculty", "url": "https://vignannirula.org/faculty/cse", "extract_type": "div", "class": "item"},
    {"heading": "VNITSW ECE Faculty", "url": "https://vignannirula.org/faculty/ece", "extract_type": "div", "class": "item"},
    {"heading": "Vignan Nirula Governing Body", "url": "https://vignannirula.org/gbody.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Academic Committee", "url": "https://vignannirula.org/acadamicommitte.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Finance Committee", "url": "https://vignannirula.org/Finance.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Student Activities Committee (SAC)", "url": "https://vignannirula.org/sac.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Student Welfare Committee (SWC)", "url": "https://vignannirula.org/swc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Scholarship Committee (SC)", "url": "https://vignannirula.org/sc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Institute Newsletter Committee (INC)", "url": "https://vignannirula.org/inc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Discipline Committee (DC)", "url": "https://vignannirula.org/dc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Website Maintenance Committee (WMC)", "url": "https://vignannirula.org/wmc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Purchase Committee (PC)", "url": "https://vignannirula.org/pc.php", "extract_type": "table"},
    {"heading": "Vignan Nirula Courses Offered", "url": "https://vignannirula.org/courseS.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW Computer Science and Engineering (CSE)", "url": "https://vignannirula.org/csc.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW Electronics and Communication Engineering (ECE)", "url": "https://vignannirula.org/ece.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW Information Technology (IT)", "url": "https://vignannirula.org/it.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW Electrical & Electronics Engineering (EEE)", "url": "https://vignannirula.org/eee.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW CSE-Artificial Intelligence and Machine Learning", "url": "https://vignannirula.org/cscaiml.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW CSE-Data Science", "url": "https://vignannirula.org/cscds.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW Basic Sciences & Humanities", "url": "https://vignannirula.org/bsh.php", "extract_type": "p_li_ol"},
    {"heading": "About VNITSW MBA Program", "url": "https://vignannirula.org/mba.php", "extract_type": "p_li_ol"},
]

# ==============================================================================
# VIGNAN LARA COLLEGE URLS
# ==============================================================================
vignanlara_urls_data = [
    {"heading": "Vignan's LARA Institute of Technology & Science Chairman Information", "url": "https://www.vignanlara.org/chairman.php", "extract_type": "div", "class": "chairman-info"},
    {"heading": "Vignan's LARA Institute of Technology & Science CSE Branch Students 2022-2026 Batch", "url": "https://www.vignanlara.org/cse/students?batch=2022", "extract_type": "table"},
    {"heading": "Vignan's LARA Institute of Technology & Science CSE Faculty", "url": "https://www.vignanlara.org/cse/faculty.php", "extract_type": "div", "class": "item"},
    {"heading": "About Vignan's Lara Institute of Technology & Science", "url": "https://www.vignanlara.org/aboutus/about-vlits.php", "extract_type": "p_li_ol"},
    {"heading": "Vignan Lara Governing Body", "url": "https://www.vignanlara.org/aboutus/gbody.php", "extract_type": "table"},
    {"heading": "Vignan Lara Academic Council", "url": "https://www.vignanlara.org/aboutus/academiccouncil.php", "extract_type": "table"},
    {"heading": "Vignan Lara Board of Studies", "url": "https://www.vignanlara.org/aboutus/bos.php", "extract_type": "table"},
    {"heading": "Vignan Lara Admission Criteria and Procedure", "url": "https://www.vignanlara.org/admissions/eligibility.php", "extract_type": "p_li_ol"},
    {"heading": "Vignan Lara Programs Offered", "url": "https://www.vignanlara.org/admissions/available.php", "extract_type": "table"},
    {"heading": "Vignan Lara Intake and Fee Details", "url": "https://www.vignanlara.org/admissions/intake.php", "extract_type": "table"},
    {"heading": "Vignan Lara Examination Cell Information", "url": "https://www.vignanlara.org/examcell/ep.php", "extract_type": "p_li_ol"},
    {"heading": "Vignan Lara Exam Cell Staff", "url": "https://www.vignanlara.org/examcell/es.php", "extract_type": "table"},
    {"heading": "Vignan Lara Training and Placement Cell", "url": "https://www.vignanlara.org/placements/T&PCell.php", "extract_type": "p_li_ol"},
    {"heading": "Vignan Lara Awards and Recognition", "url": "https://www.vignanlara.org/sesres/awac.php", "extract_type": "table"},
     {
 "heading": "Vignan Lara Hostel Facilities",
 "url": "https://www.vignanlara.org/facilities/hostels.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Transport Facilities",
 "url": "https://www.vignanlara.org/facilities/transport.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Canteen Facilities",
 "url": "https://www.vignanlara.org/facilities/canteen.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Sports Facilities",
 "url": "https://www.vignanlara.org/facilities/sports.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Central Library",
 "url": "https://www.vignanlara.org/facilities/library.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Medical Dispensary",
 "url": "https://www.vignanlara.org/facilities/md.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Lara Auditorium and Seminar Halls",
 "url": "https://www.vignanlara.org/facilities/sh.php",
 "extract_type": "p_li_ol"
},
{
 "heading": "Vignan Open Air Auditorium",
 "url": "https://www.vignanlara.org/facilities/aoa.php",
 "extract_type": "p_li_ol"
},

]


# ==============================================================================
# SCRAPING LOGIC
# ==============================================================================

def scrape_faculty(soup, base_url):
    """
    Scrapes faculty details from a BeautifulSoup object.
    Extracts each faculty member's image URL, name, and qualifications.

    Args:
        soup (BeautifulSoup): The parsed HTML content of the page.
        base_url (str): The base URL of the page for resolving relative image paths.

    Returns:
        list: A list of dictionaries, where each dictionary represents a faculty member.
    """
    faculty_items = soup.find_all("div", class_="item")
    faculty_data = []
    
    for item in faculty_items:
        # Extract image URL
        thumb_div = item.find("div", class_="thumb")
        img_tag = thumb_div.find("img") if thumb_div else None
        image_url = img_tag["src"] if img_tag and "src" in img_tag.attrs else ""
        image_url = urljoin(base_url, image_url) # Make URL absolute
        image_url = quote(image_url, safe=':/') # Encode special characters
        
        # Extract name and qualifications
        info_div = item.find("div", class_="info")
        name = ""
        qualifications = ""
        if info_div:
            big_tag = info_div.find("big")
            b_tag = big_tag.find("b") if big_tag else None
            if b_tag:
                name = b_tag.get_text(strip=True)
            info_text = info_div.get_text(separator="\n", strip=True)
            parts = info_text.split("\n")
            if len(parts) >= 2:
                qualifications = parts[1]
        
        faculty_data.append({
            "image_url": image_url, 
            "name": name, 
            "qualifications": qualifications
        })
    return faculty_data

def table_to_csv(table):
    """
    Converts a BeautifulSoup <table> element into a CSV formatted string.

    Args:
        table (Tag): A BeautifulSoup Tag object representing an HTML table.

    Returns:
        str: A string containing the table data in CSV format.
    """
    rows = table.find_all('tr')
    csv_lines = []
    for row in rows:
        cells = row.find_all(['td', 'th'])
        cell_texts = []
        for cell in cells:
            # Get text and clean it up
            text = cell.get_text(strip=True)
            # Handle quotes for CSV compatibility
            text = text.replace('"', '""')
            if any(c in text for c in [',', '\n', '"']):
                text = f'"{text}"'
            cell_texts.append(text)
        csv_line = ",".join(cell_texts)
        csv_lines.append(csv_line)
    return "\n".join(csv_lines)

def fetch_and_extract(url, extract_type, class_name=None):
    """
    Fetches content from a URL and extracts data based on specified rules.

    Args:
        url (str): The URL to scrape.
        extract_type (str): The type of data to extract ('table', 'p_li_ol', 'div', etc.).
        class_name (str, optional): The CSS class to target for 'div' extraction.

    Returns:
        str: The extracted and formatted content, or an error message if scraping fails.
    """
    try:
        # Set a timeout to prevent the script from hanging indefinitely
        response = requests.get(url, timeout=15)
        # Check for HTTP errors (like 404 Not Found, 500 Internal Server Error)
        if response.status_code != 200:
            return f"Error: Failed to retrieve content from {url} (Status code: {response.status_code})\n"
    except requests.exceptions.RequestException as e:
        return f"Error: Could not fetch URL {url}. Reason: {e}\n"

    soup = BeautifulSoup(response.content, 'html.parser')
    content = ""

    # Special handler for faculty pages
    if extract_type == "div" and class_name == "item":
        faculty_data = scrape_faculty(soup, url)
        if not faculty_data:
            return f"Info: No faculty data found at {url} with class '{class_name}'.\n"
        for faculty in faculty_data:
            content += f"Faculty Name: {faculty['name']}\n"
            content += f"Faculty Image: {faculty['image_url']}\n"
            content += f"Qualifications: {faculty['qualifications']}\n"
            content += "-" * 40 + "\n"
        return content

    # Generic handlers for other types
    elements = []
    if extract_type == "table":
        elements = soup.find_all('table')
        if not elements: return f"Info: No tables found at {url}.\n"
        return "\n\n".join([table_to_csv(table) for table in elements]) + "\n"
    
    elif extract_type == "p_li_ol":
        elements = soup.find_all(['p', 'li', 'ol'])
    
    elif extract_type == "div" and class_name:
        elements = soup.find_all('div', class_=class_name)
        
    else:
        return f"Error: Unsupported extraction type '{extract_type}' for URL {url}.\n"

    if not elements:
        return f"Info: No matching elements found for type '{extract_type}' at {url}.\n"
    
    return "\n".join([tag.get_text(strip=True) for tag in elements]) + "\n"

def main():
    """
    Main function to drive the scraping process for all configured colleges.
    It iterates through each college, writes its data to a dedicated file.
    """
    colleges_to_scrape = [
        {
            "name": "Vignan Nirula",
            "urls_data": vignannirula_urls_data,
            "output_file": "vignannirula.txt",
            "history_data": vignannirula_history_data
        },
        {
            "name": "Vignan Lara",
            "urls_data": vignanlara_urls_data,
            "output_file": "vignanlara.txt",
            "history_data": vignanlara_history_data
        }
    ]

    for college in colleges_to_scrape:
        print(f"--- Starting scrape for {college['name']} ---")
        with open(college['output_file'], 'w', encoding='utf-8') as file:
            # 1. Prepend static historical data
            print(f"  > Writing static historical data for {college['name']}...")
            file.write(college['history_data'])
            file.write("\n\n")
            
            # 2. Scrape dynamic data from URLs
            total_urls = len(college['urls_data'])
            for i, entry in enumerate(college['urls_data']):
                heading = entry.get('heading', 'No Heading')
                url = entry['url'].strip()
                extract_type = entry['extract_type']
                class_name = entry.get('class')
                
                print(f"  > ({i+1}/{total_urls}) Scraping: {url}")
                
                file.write(f"=============================================== {heading} ===========================================\n\n")
                content = fetch_and_extract(url, extract_type, class_name)
                file.write(content)
                file.write("\n\n")

        print(f"--- Finished scraping for {college['name']}. Data saved to {college['output_file']} ---\n")

if __name__ == "__main__":
    main()