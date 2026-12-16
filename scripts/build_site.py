#!/usr/bin/env python3
"""Build the main pages of futuresightanalytics.eu.

Usage (from the repo root):
    python3 scripts/build_site.py

Writes index.html, consultancy/, recruitment/, industries/, case-studies/,
about/ and contact/ (each an index.html), plus sitemap_pages.xml.
Structured data for the home, consultancy and recruitment pages lives in
scripts/site/*.jsonld.json; FAQ text on those pages is rendered from the
FAQPage entries there, so the visible answers always match the schema.

Facts used here are the verified ones: six years in business, consultants
with 12+ years' experience, 25+ projects, 15+ clients, Irish company
no. 698820. Do not add client names, testimonials or prices.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_kit import (  # noqa: E402
    ARROW, EMAIL_SOLUTIONS, EMAIL_TALENT, GROUP_ORDER, ORG_ID, PAGES, ROOT, SITE, TODAY, CALENDLY, CALENDLY_EMBED,
    breadcrumb_html, breadcrumb_ld, candidate_form, consult_form, contact_points, cta_band, e,
    employer_form, faq_html, footer, head, header, icon, subnav, write,
)

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")


def load_ld(name):
    with open(os.path.join(DATA, f"{name}.jsonld.json"), encoding="utf-8") as f:
        return json.load(f)


def faqs_from(ld):
    for node in ld.get("@graph", []):
        if node.get("@type") == "FAQPage":
            return [(q["name"], q["acceptedAnswer"]["text"]) for q in node["mainEntity"]]
    return []


def landing(path):
    return next(p for p in PAGES if p["path"] == path)


# ====================================================================== shared content
STATS = [
    ("6", "", "Years in business"),
    ("12", "+", "Years of hands-on experience per consultant"),
    ("25", "+", "Data and AI projects delivered"),
    ("15", "+", "Clients across Europe, the UK and North America"),
]


def stats_html(light=False):
    cells = "".join(
        f'<div class="stat"><div class="stat-value" data-count="{n}"><span class="n">{n}</span>{f"<sup>{s}</sup>" if s else ""}</div>'
        f'<span class="stat-label">{e(l)}</span></div>'
        for n, s, l in STATS
    )
    return f'<div class="stats{" stats--light" if light else ""}" data-reveal>{cells}</div>'


TOOLS = ["Snowflake", "Databricks", "Informatica", "dbt", "Apache Airflow", "Microsoft Fabric", "Power BI", "Tableau",
         "AWS", "Azure", "Kafka", "Python", "PyTorch", "MLflow", "Azure OpenAI", "Amazon Bedrock", "Snowflake Cortex",
         "Apache Iceberg", "SQL Server", "Teradata"]


# Monochrome brand marks from Simple Icons (CC0). Brands that asked Simple Icons
# to remove their marks (Microsoft, AWS, Tableau, dbt, Informatica) stay as text.
TOOL_LOGOS = {
    "Snowflake": "M24 3.459c0 .646-.418 1.18-1.141 1.18-.723 0-1.142-.534-1.142-1.18 0-.647.419-1.18 1.142-1.18.723 0 1.141.533 1.141 1.18zm-.228 0c0-.533-.38-.951-.913-.951s-.913.38-.913.95c0 .533.38.952.913.952.57 0 .913-.419.913-.951zm-1.37-.533h.495c.266 0 .456.152.456.38 0 .153-.076.229-.19.305l.19.266v.038h-.266l-.19-.266h-.229v.266h-.266zm.495.228h-.229v.267h.229c.114 0 .152-.038.152-.114.038-.077-.038-.153-.152-.153zM7.602 12.4c.038-.151.076-.304.076-.456 0-.114-.038-.228-.038-.342-.114-.343-.304-.647-.646-.838l-4.87-2.777c-.685-.38-1.56-.152-1.94.533-.381.685-.153 1.56.532 1.94l2.701 1.56-2.701 1.56c-.685.38-.913 1.256-.533 1.94.38.685 1.256.914 1.94.533l4.832-2.777c.343-.267.571-.533.647-.876zm1.332 2.626c-.266-.038-.57.038-.837.19l-4.832 2.777c-.685.38-.913 1.256-.532 1.94.38.686 1.255.914 1.94.533l2.701-1.56v3.12c0 .8.647 1.408 1.446 1.408.799 0 1.407-.647 1.407-1.408v-5.592c0-.761-.57-1.37-1.293-1.408zm4.946-6.088c.266.038.57-.038.837-.19l4.832-2.777c.685-.38.913-1.256.532-1.94-.38-.686-1.255-.914-1.94-.533l-2.701 1.56V1.975c0-.799-.647-1.408-1.446-1.408-.799 0-1.446.609-1.446 1.408V7.53c0 .76.609 1.37 1.332 1.407zM3.265 5.97l4.832 2.777c.266.152.533.19.837.19.723-.038 1.331-.684 1.331-1.407V1.975c0-.799-.646-1.408-1.407-1.408-.799 0-1.446.647-1.446 1.408v3.12l-2.701-1.56c-.685-.38-1.56-.152-1.94.533-.419.646-.19 1.521.494 1.902zm9.093 6.011a.412.412 0 00-.114-.266l-.57-.571a.346.346 0 00-.267-.114.412.412 0 00-.266.114l-.571.57a.411.411 0 00-.114.267c0 .076.038.19.114.267l.57.57a.345.345 0 00.267.114c.076 0 .19-.038.266-.114l.571-.57a.412.412 0 00.114-.267zm1.598.533L11.94 14.53c-.039.038-.153.114-.229.114h-.608a.411.411 0 01-.267-.114L8.82 12.514a.408.408 0 01-.076-.229v-.608c0-.076.038-.19.114-.267l2.016-2.016a.41.41 0 01.267-.114h.608a.41.41 0 01.267.114l2.016 2.016a.347.347 0 01.114.267v.608c-.076.077-.114.19-.19.229zm5.593 5.44l-4.832-2.777c-.266-.152-.57-.19-.837-.152-.723.038-1.332.684-1.332 1.408v5.554c0 .8.647 1.408 1.408 1.408.799 0 1.446-.647 1.446-1.408v-3.12l2.7 1.56c.686.38 1.561.152 1.941-.533.419-.646.19-1.521-.494-1.94zm2.549-7.533l-2.701 1.56 2.7 1.56c.686.38.914 1.256.533 1.94-.38.685-1.255.913-1.94.533l-4.832-2.778a1.644 1.644 0 01-.647-.798c-.037-.153-.076-.305-.076-.457 0-.114.039-.228.039-.342.114-.343.342-.647.646-.837l4.832-2.778c.685-.38 1.56-.152 1.94.533.457.609.19 1.484-.494 1.864",
    "Databricks": "M.95 14.184L12 20.403l9.919-5.55v2.21L12 22.662l-10.484-5.96-.565.308v.77L12 24l11.05-6.218v-4.317l-.515-.309L12 19.118l-9.867-5.653v-2.21L12 16.805l11.05-6.218V6.32l-.515-.308L12 11.974 2.647 6.681 12 1.388l7.76 4.368.668-.411v-.566L12 0 .95 6.27v.72L12 13.207l9.919-5.55v2.26L12 15.52 1.516 9.56l-.565.308Z",
    "Apache Airflow": "M17.195 16.822l4.002-4.102C23.55 10.308 23.934 5.154 24 .43a.396.396 0 0 0-.246-.373.392.392 0 0 0-.437.09l-6.495 6.658-4.102-4.003C10.309.45 5.154.066.43 0H.423a.397.397 0 0 0-.277.683l6.658 6.494-4.003 4.103C.45 13.692.065 18.846 0 23.57a.398.398 0 0 0 .683.282l6.494-6.657 3.934 3.837.17.165c2.41 2.353 7.565 2.737 12.288 2.803h.006a.397.397 0 0 0 .277-.683l-6.657-6.495zm-.409-9.476c.04.115.05.24.031.344-.17.96-1.593 2.538-4.304 3.870a.597.597 0 0 0-.08-.079c1.432-3.155 1.828-5.61 1.175-7.322l3.058 2.984.12.203zm-.131 9.44a.73.73 0 0 1-.347.031c-.96-.171-2.537-1.594-3.870-4.307a.656.656 0 0 0 .08-.078l-.001.001c3.155 1.432 5.610 1.830 7.324 1.174l-2.969 3.043M23.568.392a.05.05 0 0 1 .052-.011c.018.006.03.024.029.043-.065 4.655-.437 9.726-2.703 12.05-1.53 1.565-4.326 1.419-8.283-.377.006-.037.021-.07.02-.108 0-.044-.017-.082-.026-.123 2.83-1.39 4.315-3.037 4.506-4.115.057-.322-.009-.542-.102-.688l6.507-6.670V.392zM.393.43A.045.045 0 0 1 .382.38C.39.36.403.343.425.35c4.655.065 9.727.438 12.05 2.703l.002.002c1.56 1.527 1.415 4.323-.379 8.28-.033-.005-.062-.02-.097-.02h-.008c-.045.001-.084.019-.126.027-1.39-2.83-3.037-4.314-4.115-4.506-.323-.057-.542.01-.688.103L.393.43zm11.94 11.563a.331.331 0 0 1-.327.335H12a.332.332 0 0 1-.004-.661c.172.016.333.144.335.326h.002zm-5.12 4.661a.722.722 0 0 1-.03-.345c.17-.96 1.595-2.54 4.309-3.873.013.016.019.035.033.05.013.012.03.017.044.028-1.434 3.158-1.83 5.613-1.177 7.326l-3.041-2.967m-.006-9.659a.735.735 0 0 1 .345-.031c.961.17 2.54 1.594 3.871 4.306a.597.597 0 0 0-.079.08c-2.167-.983-4.007-1.484-5.498-1.484-.68 0-1.289.103-1.825.308L7.128 7.35M.43 23.607c-.018.018-.038.015-.052.01-.019-.007-.028-.021-.028-.043.065-4.654.437-9.725 2.703-12.049 1.527-1.565 4.325-1.419 8.286.378-.006.035-.02.067-.02.104 0 .043.018.083.026.124-2.831 1.391-4.317 3.04-4.51 4.117-.057.322.01.542.103.688L.43 23.607zm23.144.042c-4.655-.065-9.726-.437-12.05-2.703l-.005-.006c-1.56-1.526-1.412-4.322.383-8.279.033.005.064.02.098.02h.009c.043 0 .08-.018.122-.027 1.39 2.832 3.036 4.317 4.115 4.51.083.014.16.021.23.021a.776.776 0 0 0 .45-.133l6.68 6.516c.02.02.016.04.01.052a.042.042 0 0 1-.042.029z",
    "Kafka": "M9.71 2.136a1.43 1.43 0 0 0-2.047 0h-.007a1.48 1.48 0 0 0-.421 1.042c0 .41.161.777.422 1.039l.007.007c.257.264.616.426 1.019.426.404 0 .766-.162 1.027-.426l.003-.007c.261-.262.421-.629.421-1.039 0-.408-.159-.777-.421-1.042H9.71zM8.683 22.295c.404 0 .766-.167 1.027-.429l.003-.008c.261-.261.421-.631.421-1.036 0-.41-.159-.778-.421-1.044H9.71a1.42 1.42 0 0 0-1.027-.432 1.4 1.4 0 0 0-1.020.432h-.007c-.26.266-.422.634-.422 1.044 0 .406.161.775.422 1.036l.007.008c.258.262.617.429 1.02.429zm7.89-4.462c.359-.096.683-.33.882-.684l.027-.052a1.47 1.47 0 0 0 .114-1.067 1.454 1.454 0 0 0-.675-.896l-.021-.014a1.425 1.425 0 0 0-1.078-.132c-.36.091-.684.335-.881.686-.2.349-.241.75-.146 1.119.099.363.33.691.675.896h.002c.346.203.737.239 1.101.144zm-6.405-7.342a2.083 2.083 0 0 0-1.485-.627c-.58 0-1.103.242-1.482.627-.378.385-.612.916-.612 1.507s.233 1.124.612 1.514a2.08 2.08 0 0 0 2.967 0c.379-.39.612-.923.612-1.514s-.233-1.122-.612-1.507zm-.835-2.51c.843.141 1.6.552 2.178 1.144h.004c.092.093.182.196.265.299l1.446-.851a3.176 3.176 0 0 1-.047-1.808 3.149 3.149 0 0 1 1.456-1.926l.025-.016a3.062 3.062 0 0 1 2.345-.306c.77.21 1.465.721 1.898 1.482v.002c.431.757.518 1.626.313 2.408a3.145 3.145 0 0 1-1.456 1.928l-.198.118h-.02a3.095 3.095 0 0 1-2.154.201 3.127 3.127 0 0 1-1.514-.944l-1.444.848a4.162 4.162 0 0 1 0 2.879l1.444.846c.413-.47.939-.789 1.514-.944a3.041 3.041 0 0 1 2.371.319l.048.023v.002a3.17 3.17 0 0 1 1.408 1.906 3.215 3.215 0 0 1-.313 2.405l-.026.053-.003-.005a3.147 3.147 0 0 1-1.867 1.436 3.096 3.096 0 0 1-2.371-.318v-.006a3.156 3.156 0 0 1-1.456-1.927 3.175 3.175 0 0 1 .047-1.805l-1.446-.848a3.905 3.905 0 0 1-.265.294l-.004.005a3.938 3.938 0 0 1-2.178 1.138v1.699a3.09 3.09 0 0 1 1.56.862l.002.004c.565.572.914 1.368.914 2.243 0 .873-.35 1.664-.914 2.239l-.002.009a3.1 3.1 0 0 1-2.21.931 3.1 3.1 0 0 1-2.206-.93h-.002v-.009a3.186 3.186 0 0 1-.916-2.239c0-.875.35-1.672.916-2.243v-.004h.002a3.1 3.1 0 0 1 1.558-.862v-1.699a3.926 3.926 0 0 1-2.176-1.138l-.006-.005a4.098 4.098 0 0 1-1.173-2.874c0-1.122.452-2.136 1.173-2.872h.006a3.947 3.947 0 0 1 2.176-1.144V6.289a3.137 3.137 0 0 1-1.558-.864h-.002v-.004a3.192 3.192 0 0 1-.916-2.243c0-.871.35-1.669.916-2.243l.002-.002A3.084 3.084 0 0 1 8.683 0c.861 0 1.641.355 2.21.932v.002h.002c.565.574.914 1.372.914 2.243 0 .876-.35 1.667-.914 2.243l-.002.005a3.142 3.142 0 0 1-1.56.864v1.692zm8.121-1.129l-.012-.019a1.452 1.452 0 0 0-.87-.668 1.43 1.43 0 0 0-1.103.146h.002c-.347.2-.58.529-.677.896-.095.365-.054.768.146 1.119l.007.009c.2.347.519.579.874.673.357.103.755.059 1.098-.144l.019-.009a1.47 1.47 0 0 0 .657-.885 1.493 1.493 0 0 0-.141-1.118",
    "Python": "M11.858 0c-.978.005-1.913.088-2.736.234C6.7.662 6.26 1.558 6.26 3.21v2.182h5.725v.727H4.111c-1.664 0-3.121 1-3.577 2.903-.526 2.181-.549 3.542 0 5.82.407 1.694 1.379 2.902 3.043 2.902h1.969v-2.616c0-1.89 1.635-3.557 3.576-3.557h5.72c1.591 0 2.862-1.31 2.862-2.91v-5.45c0-1.553-1.309-2.718-2.863-2.977A18 18 0 0 0 11.858 0M8.762 1.755c.591 0 1.074.491 1.074 1.095 0 .601-.483 1.087-1.074 1.087A1.08 1.08 0 0 1 7.688 2.85c0-.604.48-1.095 1.074-1.095m9.656 4.364v2.543c0 1.971-1.671 3.63-3.577 3.63H9.122c-1.566 0-2.862 1.34-2.862 2.910v5.452c0 1.551 1.349 2.464 2.862 2.91 1.813.532 3.55.628 5.72 0 1.44-.418 2.862-1.258 2.862-2.91V18.47h-5.719v-.727h8.582c1.664 0 2.284-1.16 2.862-2.903.598-1.793.573-3.518 0-5.819-.41-1.656-1.196-2.903-2.862-2.903zm-3.216 13.807a1.08 1.08 0 0 1 1.074 1.088c0 .604-.48 1.094-1.074 1.094-.592 0-1.075-.49-1.075-1.094 0-.601.483-1.088 1.075-1.088",
    "PyTorch": "M12.005 0L4.952 7.053a9.865 9.865 0 000 14.022 9.866 9.866 0 0014.022 0c3.984-3.9 3.986-10.205.085-14.023l-1.744 1.743c2.904 2.905 2.904 7.634 0 10.538s-7.634 2.904-10.538 0-2.904-7.634 0-10.538l4.647-4.646.582-.665zm3.568 3.899a1.327 1.327 0 00-1.327 1.327 1.327 1.327 0 001.327 1.328A1.327 1.327 0 0016.9 5.226 1.327 1.327 0 0015.573 3.9z",
    "MLflow": "M11.883.002a12.044 12.044 0 0 0-9.326 19.463l3.668-2.694A7.573 7.573 0 0 1 12.043 4.45v2.867l6.908-5.14A12.012 12.012 0 0 0 11.883.002zm9.562 4.533L17.777 7.23a7.573 7.573 0 0 1-5.818 12.322v-2.867l-6.908 5.14a12.046 12.046 0 0 0 16.394-17.29z",
    "Teradata": "M12 0C5 0 0 5.650 0 12.08C0 18.83 5 24 12 24S24 18.83 24 12.08C24 5.65 19 0 12 0M8.47 3.44H11.97V6.7H15.55V9.56H11.97V14.78C11.97 16.36 12.74 17.05 13.9 17.05C14.32 17.05 14.88 16.93 15.41 16.73C15.79 17.73 16.46 18.63 17.18 19.35A7 7 0 0 1 13.66 20.32C10.54 20.32 8.47 18.67 8.47 15.04V3.45Z"
}


# Official brand colours (Simple Icons). Kafka's is near-black, so it uses its
# on-dark white version; Python uses its blue and yellow via a gradient.
TOOL_COLOURS = {
    "Snowflake": "#29B5E8", "Databricks": "#FF3621", "Apache Airflow": "#017CEE", "Kafka": "#FFFFFF",
    "Python": "url(#py-tone)", "PyTorch": "#EE4C2C", "MLflow": "#0194E2", "Teradata": "#F37440",
}
TOOL_LOGO_ALIAS = {"Snowflake Cortex": "Snowflake"}
# Official Apache Iceberg project mark (iceberg.apache.org/assets/images/Iceberg-logo.svg),
# circle only, kept in its own colours. Defined once and reused.
ICEBERG_SYMBOL = '<symbol id="logo-iceberg" viewBox="624 20 180 190"><path style="opacity:0.973" fill="#b8e1f3" d="M 764.5,63.5 C 750.833,63.5 737.167,63.5 723.5,63.5C 723.5,61.5 723.5,59.5 723.5,57.5C 728.607,57.8345 732.94,57.5012 736.5,56.5C 734.073,54.4424 731.407,52.6091 728.5,51C 706.167,50.3333 683.833,50.3333 661.5,51C 657.764,52.4098 654.098,53.9098 650.5,55.5C 647.053,57.0541 645.053,59.7208 644.5,63.5C 659.833,63.5 675.167,63.5 690.5,63.5C 690.173,73.6806 690.506,83.6806 691.5,93.5C 691.5,97.8333 691.5,102.167 691.5,106.5C 691.167,106.5 690.833,106.5 690.5,106.5C 672.032,98.7651 653.699,90.7651 635.5,82.5C 648.016,76.4095 660.683,70.5762 673.5,65C 663.506,64.5002 653.506,64.3335 643.5,64.5C 635.016,63.507 626.349,63.1736 617.5,63.5C 634.269,36.5202 658.769,22.8535 691,22.5C 723.231,22.8535 747.731,36.5202 764.5,63.5 Z"/><path style="opacity:1" fill="#f5fafd" d="M 736.5,56.5 C 707.662,56.8313 678.995,56.498 650.5,55.5C 654.098,53.9098 657.764,52.4098 661.5,51C 683.833,50.3333 706.167,50.3333 728.5,51C 731.407,52.6091 734.073,54.4424 736.5,56.5 Z"/><path style="opacity:1" fill="#eaf7fd" d="M 650.5,55.5 C 678.995,56.498 707.662,56.8313 736.5,56.5C 732.94,57.5012 728.607,57.8345 723.5,57.5C 723.5,59.5 723.5,61.5 723.5,63.5C 712.5,63.5 701.5,63.5 690.5,63.5C 675.167,63.5 659.833,63.5 644.5,63.5C 645.053,59.7208 647.053,57.0541 650.5,55.5 Z"/><path style="opacity:1" fill="#4b94cb" d="M 617.5,63.5 C 626.349,63.1736 635.016,63.507 643.5,64.5C 643.5,65.1667 643.167,65.5 642.5,65.5C 634.167,64.8333 625.833,64.1667 617.5,63.5 Z"/><path style="opacity:0.985" fill="#277abe" d="M 617.5,63.5 C 625.833,64.1667 634.167,64.8333 642.5,65.5C 640.013,70.4734 637.513,75.4734 635,80.5C 636.926,89.255 640.26,97.5884 645,105.5C 650.7,114.257 656.867,122.591 663.5,130.5C 663.569,135.854 663.902,141.187 664.5,146.5C 664.351,147.552 664.517,148.552 665,149.5C 673.707,158.704 682.207,168.037 690.5,177.5C 691.077,178.773 691.743,178.773 692.5,177.5C 699.178,166.139 705.845,154.806 712.5,143.5C 717.46,139.712 722.293,135.712 727,131.5C 727.5,122.506 727.666,113.506 727.5,104.5C 733.833,97.1667 740.167,89.8333 746.5,82.5C 746.804,81.8501 747.137,81.1835 747.5,80.5C 745.5,75.5 743.5,70.5 741.5,65.5C 749.472,64.5023 757.472,64.169 765.5,64.5C 777.293,84.3207 780.793,105.654 776,128.5C 767.539,160.962 747.372,182.462 715.5,193C 672.603,202.376 639.103,188.876 615,152.5C 602.206,127.892 600.539,102.559 610,76.5C 612.022,71.7768 614.522,67.4434 617.5,63.5 Z"/><path style="opacity:1" fill="#68c1ea" d="M 723.5,64.5 C 723.5,73.8333 723.5,83.1667 723.5,92.5C 713.663,97.3434 703.663,102.01 693.5,106.5C 692.833,106.5 692.5,106.833 692.5,107.5C 692.167,107.5 691.833,107.5 691.5,107.5C 691.5,107.167 691.5,106.833 691.5,106.5C 691.5,102.167 691.5,97.8333 691.5,93.5C 691.5,83.8333 691.5,74.1667 691.5,64.5C 702.167,64.5 712.833,64.5 723.5,64.5 Z"/><path style="opacity:1" fill="#4e8bc9" d="M 723.5,63.5 C 737.167,63.5 750.833,63.5 764.5,63.5C 765.167,63.5 765.5,63.8333 765.5,64.5C 757.472,64.169 749.472,64.5023 741.5,65.5C 743.5,70.5 745.5,75.5 747.5,80.5C 747.137,81.1835 746.804,81.8501 746.5,82.5C 738.712,85.5608 731.045,88.8941 723.5,92.5C 723.5,83.1667 723.5,73.8333 723.5,64.5C 723.5,64.1667 723.5,63.8333 723.5,63.5 Z"/><path style="opacity:1" fill="#a2d8f1" d="M 690.5,63.5 C 701.5,63.5 712.5,63.5 723.5,63.5C 723.5,63.8333 723.5,64.1667 723.5,64.5C 712.833,64.5 702.167,64.5 691.5,64.5C 691.5,74.1667 691.5,83.8333 691.5,93.5C 690.506,83.6806 690.173,73.6806 690.5,63.5 Z"/><path style="opacity:1" fill="#90d4f0" d="M 643.5,64.5 C 653.506,64.3335 663.506,64.5002 673.5,65C 660.683,70.5762 648.016,76.4095 635.5,82.5C 653.699,90.7651 672.032,98.7651 690.5,106.5C 690.141,108.371 689.141,109.871 687.5,111C 679.021,116.985 671.021,123.485 663.5,130.5C 656.867,122.591 650.7,114.257 645,105.5C 640.26,97.5884 636.926,89.255 635,80.5C 637.513,75.4734 640.013,70.4734 642.5,65.5C 643.167,65.5 643.5,65.1667 643.5,64.5 Z"/><path style="opacity:1" fill="#266fa8" d="M 746.5,82.5 C 740.167,89.8333 733.833,97.1667 727.5,104.5C 716.812,105.28 706.145,106.28 695.5,107.5C 694.584,107.457 693.917,107.124 693.5,106.5C 703.663,102.01 713.663,97.3434 723.5,92.5C 731.045,88.8941 738.712,85.5608 746.5,82.5 Z"/><path style="opacity:1" fill="#4d8ac8" d="M 727.5,104.5 C 727.666,113.506 727.5,122.506 727,131.5C 722.293,135.712 717.46,139.712 712.5,143.5C 712.167,142.833 711.833,142.167 711.5,141.5C 704.628,130.419 698.295,119.086 692.5,107.5C 692.5,106.833 692.833,106.5 693.5,106.5C 693.917,107.124 694.584,107.457 695.5,107.5C 706.145,106.28 716.812,105.28 727.5,104.5 Z"/><path style="opacity:1" fill="#abdcf1" d="M 690.5,106.5 C 690.833,106.5 691.167,106.5 691.5,106.5C 691.5,106.833 691.5,107.167 691.5,107.5C 691.5,115.5 691.5,123.5 691.5,131.5C 691.167,131.5 690.833,131.5 690.5,131.5C 681.502,131.119 672.502,130.786 663.5,130.5C 671.021,123.485 679.021,116.985 687.5,111C 689.141,109.871 690.141,108.371 690.5,106.5 Z"/><path style="opacity:1" fill="#54a5d7" d="M 691.5,107.5 C 691.833,107.5 692.167,107.5 692.5,107.5C 698.295,119.086 704.628,130.419 711.5,141.5C 704.456,138.721 697.789,135.388 691.5,131.5C 691.5,123.5 691.5,115.5 691.5,107.5 Z"/><path style="opacity:1" fill="#b6e0f2" d="M 663.5,130.5 C 672.502,130.786 681.502,131.119 690.5,131.5C 690.5,138.833 690.5,146.167 690.5,153.5C 683.125,152.66 675.791,151.493 668.5,150C 666.973,148.968 665.64,147.801 664.5,146.5C 663.902,141.187 663.569,135.854 663.5,130.5 Z"/><path style="opacity:1" fill="#58afde" d="M 690.5,131.5 C 690.833,131.5 691.167,131.5 691.5,131.5C 697.789,135.388 704.456,138.721 711.5,141.5C 711.833,142.167 712.167,142.833 712.5,143.5C 705.734,146.382 699.067,149.549 692.5,153C 691.544,156.394 691.211,159.894 691.5,163.5C 690.521,160.375 690.187,157.042 690.5,153.5C 690.5,146.167 690.5,138.833 690.5,131.5 Z"/><path style="opacity:1" fill="#266fa8" d="M 712.5,143.5 C 705.845,154.806 699.178,166.139 692.5,177.5C 691.743,178.773 691.077,178.773 690.5,177.5C 691.486,173.03 691.819,168.363 691.5,163.5C 691.211,159.894 691.544,156.394 692.5,153C 699.067,149.549 705.734,146.382 712.5,143.5 Z"/><path style="opacity:1" fill="#8fd3f0" d="M 664.5,146.5 C 665.64,147.801 666.973,148.968 668.5,150C 675.791,151.493 683.125,152.66 690.5,153.5C 690.187,157.042 690.521,160.375 691.5,163.5C 691.819,168.363 691.486,173.03 690.5,177.5C 682.207,168.037 673.707,158.704 665,149.5C 664.517,148.552 664.351,147.552 664.5,146.5 Z"/></symbol>'

PY_GRADIENT = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
               '<linearGradient id="py-tone" x1="0" y1="0" x2="1" y2="1">'
               '<stop offset=".5" stop-color="#3776AB"/><stop offset=".5" stop-color="#FFD43B"/>'
               '</linearGradient>' + ICEBERG_SYMBOL + '</defs></svg>')


def marquee():
    def chip(t, hidden=False):
        aria = ' aria-hidden="true"' if hidden else ""
        if t == "Apache Iceberg":
            return (f'<span{aria}><svg class="tool-mark" viewBox="0 0 180 190" aria-hidden="true">'
                    f'<use href="#logo-iceberg"/></svg>{t}</span>')
        key = TOOL_LOGO_ALIAS.get(t, t)
        d = TOOL_LOGOS.get(key)
        mark = (f'<svg class="tool-mark" viewBox="0 0 24 24" aria-hidden="true"><path fill="{TOOL_COLOURS[key]}" d="{d}"/></svg>'
                if d else "")
        return f'<span{aria}>{mark}{t}</span>'
    items = "".join(chip(t) for t in TOOLS)
    dup = "".join(chip(t, True) for t in TOOLS)
    return f"""
    <div class="marquee" aria-label="Tools we build with">
        <p class="marquee-label">Tools we build with</p>
        {PY_GRADIENT}<div class="marquee-viewport"><div class="marquee-track">{items}{dup}</div></div>
    </div>
"""


# ---------------------------------------------------------------- hero diagram (SVG)
FLOW_ICONS = {
    "db": '<ellipse cx="7" cy="3.5" rx="5.5" ry="2.3"/><path d="M1.5 3.5v7c0 1.3 2.5 2.3 5.5 2.3s5.5-1 5.5-2.3v-7M1.5 7c0 1.3 2.5 2.3 5.5 2.3s5.5-1 5.5-2.3"/>',
    "users": '<circle cx="7" cy="4.3" r="2.5"/><path d="M1.8 12.5c.8-2.4 2.8-3.8 5.2-3.8s4.4 1.4 5.2 3.8"/>',
    "file": '<path d="M3 1h5l3 3v9H3z"/><path d="M8 1v3h3"/>',
    "wave": '<path d="M1 5c2-2 4 2 6 0s4 2 6 0M1 10c2-2 4 2 6 0s4 2 6 0"/>',
    "server": '<rect x="1" y="1.5" width="12" height="4.5" rx="1"/><rect x="1" y="8" width="12" height="4.5" rx="1"/><path d="M3.5 3.7h.01M3.5 10.2h.01"/>',
    "chart": '<path d="M1 13h12M3 10.5V7M7 10.5V3M11 10.5V5.5"/>',
    "model": '<circle cx="3" cy="7" r="1.7"/><circle cx="11" cy="2.8" r="1.7"/><circle cx="11" cy="11.2" r="1.7"/><path d="M4.6 6.2 9.4 3.6M4.6 7.8l4.8 2.6"/>',
    "spark": '<path d="M7 1v3M7 10v3M1 7h3M10 7h3M3 3l1.8 1.8M9.2 9.2 11 11M11 3 9.2 4.8M4.8 9.2 3 11"/>',
    "app": '<rect x="1" y="1.5" width="12" height="11" rx="2"/><path d="M1 5h12M4 8.5h6"/>',
    "clock": '<circle cx="7" cy="7" r="5.8"/><path d="M7 3.8V7l2.2 1.6"/>',
    "check": '<circle cx="7" cy="7" r="5.8"/><path d="m4.4 7.2 1.8 1.8 3.5-3.6"/>',
    "search": '<circle cx="6" cy="6" r="4.3"/><path d="m9.2 9.2 3.6 3.6"/>',
    "star": '<path d="M7 1.3 8.7 5l4 .4-3 2.7.9 4-3.6-2.1-3.6 2.1.9-4-3-2.7 4-.4z"/>',
    "inbox": '<path d="M1 8.5 3 2.5h8l2 6v4H1z"/><path d="M1 8.5h3.5l1 1.5h3l1-1.5H13"/>',
}

FLOW_HOME = {
    "title": "How a modern data platform connects",
    "desc": "Illustration: business systems such as ERP, CRM, documents, event streams and legacy warehouses feed a governed lakehouse and warehouse, which serves BI reporting, machine learning models, generative AI assistants and data products.",
    "cols": ("Sources", "Platform", "Outcomes"),
    "sources": [("erp", "ERP & finance", "SAP · ERP", "db"), ("crm", "CRM & apps", "CRM · SaaS", "users"),
                ("files", "Files & documents", "PDF · CSV", "file"), ("events", "Event streams", "Kafka · CDC", "wave"),
                ("legacy", "Legacy warehouse", "Teradata · Oracle", "server")],
    "outs": [("bi", "BI & reporting", "Power BI · Tableau", "chart"), ("ml", "ML models", "Forecasts · risk", "model"),
             ("genai", "GenAI assistants", "RAG · agents", "spark"), ("apps", "Data products", "APIs · apps", "app")],
    "core": ("Lakehouse", "& warehouse", ["ingest", "model · test", "govern · serve"], "TESTED"),
    "caption": "Illustration · hover a system",
}



def flow_svg(cfg=None):
    cfg = cfg or FLOW_HOME
    W = 560
    sources, outs = cfg["sources"], cfg["outs"]
    nw, nh = 150, 46
    src_y = [44 + i * 86 for i in range(5)]
    out_y = [78 + i * 98 for i in range(4)]
    cx0, cw, cy0, ch = 222, 116, 164, 168
    ccx, ccy = cx0 + cw / 2, cy0 + ch / 2
    parts = ['<svg viewBox="0 0 %d 470" role="img" aria-labelledby="flowTitle flowDesc">' % W,
             f'<title id="flowTitle">{e(cfg["title"])}</title>',
             f'<desc id="flowDesc">{e(cfg["desc"])}</desc>',
             '<defs><linearGradient id="coreFill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16295a"/><stop offset="1" stop-color="#0b1838"/></linearGradient>'
             '<radialGradient id="coreGlow"><stop offset="0" stop-color="rgba(34,84,245,.45)"/><stop offset="1" stop-color="rgba(34,84,245,0)"/></radialGradient></defs>',
             f'<text class="col-label" x="0" y="16">{e(cfg["cols"][0])}</text>',
             f'<text class="col-label" x="{ccx}" y="16" text-anchor="middle">{e(cfg["cols"][1])}</text>',
             f'<text class="col-label" x="{W}" y="16" text-anchor="end">{e(cfg["cols"][2])}</text>',
             f'<circle cx="{ccx}" cy="{ccy}" r="150" fill="url(#coreGlow)"/>']
    for (sid, *_), y in zip(sources, src_y):
        y0 = y + nh / 2
        parts.append(f'<path class="edge" data-from="{sid}" data-to="core" d="M{nw} {y0} C {nw + 50} {y0}, {cx0 - 40} {ccy}, {cx0} {ccy}"/>')
    for (oid, *_), y in zip(outs, out_y):
        y0 = y + nh / 2
        x1 = W - nw
        parts.append(f'<path class="edge" data-from="core" data-to="{oid}" d="M{cx0 + cw} {ccy} C {cx0 + cw + 40} {ccy}, {x1 - 50} {y0}, {x1} {y0}"/>')
    parts.append('<g class="packets"></g>')

    def node(nid, x, y, label, sub, ic):
        return (f'<g class="node" data-id="{nid}" transform="translate({x} {y})"><rect width="{nw}" height="{nh}" rx="8"/>'
                f'<g class="ico" transform="translate(12 16)">{FLOW_ICONS[ic]}</g>'
                f'<text x="34" y="20">{e(label)}</text><text class="sub" x="34" y="35">{e(sub)}</text></g>')
    for (sid, l, s, ic), y in zip(sources, src_y):
        parts.append(node(sid, 0, y, l, s, ic))
    for (oid, l, s, ic), y in zip(outs, out_y):
        parts.append(node(oid, W - nw, y, l, s, ic))
    core = cfg["core"]
    bw = 44 if len(core[3]) <= 6 else round(7 + 6.2 * len(core[3]))
    parts.append(
        f'<g class="node core" data-id="core" transform="translate({cx0} {cy0})">'
        f'<circle class="ring" cx="{cw / 2}" cy="{ch / 2}" r="104"/>'
        f'<rect width="{cw}" height="{ch}" rx="12"/>'
        f'<text x="{cw / 2}" y="40" text-anchor="middle" style="font-size:13.5px;font-weight:600">{e(core[0])}</text>'
        f'<text x="{cw / 2}" y="58" text-anchor="middle" style="font-size:13.5px;font-weight:600">{e(core[1])}</text>'
        + "".join(f'<text class="sub" x="{cw / 2}" y="{86 + i * 16}" text-anchor="middle">{e(t)}</text>' for i, t in enumerate(core[2]))
        + f'<g transform="translate({cw / 2 - bw / 2} 134)"><rect width="{bw}" height="16" rx="8" style="fill:rgba(52,211,153,.12);stroke:rgba(52,211,153,.5)"/>'
        f'<text x="{bw / 2:g}" y="11.5" text-anchor="middle" style="font:500 9px var(--mono);fill:#6ee7b7">{e(core[3])}</text></g></g>')
    parts.append('</svg>')
    return '<div class="flow" aria-hidden="false">' + "".join(parts) + f'<span class="flow-caption">{e(cfg["caption"])}</span></div>'



# ---------------------------------------------------------------- hero visuals for consultancy and recruitment
# Same visual language as the homepage flow (dark nodes, cyan/blue lines, glow, mono sub-labels),
# but each tells its own story: an orchestrated pipeline run, and a role-vs-candidate skills match.

DAG_NODES = [  # id, title, level, x, y
    ("erp", "Extract ERP", 0, 0, 36), ("crm", "Extract CRM", 0, 0, 112), ("events", "Stream events", 0, 0, 188), ("files", "Load files", 0, 0, 264),
    ("stage", "Stage raw data", 1, 144, 74), ("quality", "Quality checks", 1, 144, 226),
    ("models", "Build models", 2, 290, 150),
    ("bi", "Refresh BI", 3, 436, 36), ("ml", "Score ML", 3, 436, 112), ("rag", "Update RAG", 3, 436, 188), ("api", "Publish API", 3, 436, 264),
]
DAG_EDGES = [("erp", "stage"), ("crm", "stage"), ("events", "quality"), ("files", "quality"), ("stage", "models"), ("quality", "models"),
             ("models", "bi"), ("models", "ml"), ("models", "rag"), ("models", "api")]
DAG_LOG = ["data tests passed", "freshness within target", "lineage recorded", "owners notified"]


def dag_svg():
    nw, nh = 124, 42
    pos = {n[0]: (n[3], n[4]) for n in DAG_NODES}
    parts = ['<svg viewBox="0 0 560 470" role="img" aria-labelledby="dagTitle dagDesc">',
             '<title id="dagTitle">An orchestrated data pipeline run</title>',
             '<desc id="dagDesc">Illustration: a nightly platform run in which extract tasks for ERP, CRM, event streams and files feed staging and quality checks, then model builds, which refresh BI, score machine learning models, update a retrieval index and publish an API. Each task turns from queued to running to success, and the run finishes with tests passed, freshness checked and lineage recorded.</desc>',
             '<defs><radialGradient id="dagGlow"><stop offset="0" stop-color="rgba(34,84,245,.32)"/><stop offset="1" stop-color="rgba(34,84,245,0)"/></radialGradient></defs>',
             '<circle cx="352" cy="171" r="170" fill="url(#dagGlow)"/>',
             '<text class="col-label" x="0" y="14">Nightly platform run</text>',
             '<text class="col-label run-status" x="560" y="14" text-anchor="end">Run · succeeded</text>']
    for a, b in DAG_EDGES:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        x1, y1, y2 = x1 + nw, y1 + nh / 2, y2 + nh / 2
        mx = (x1 + x2) / 2
        parts.append(f'<path class="edge" data-from="{a}" data-to="{b}" d="M{x1} {y1} C {mx} {y1}, {mx} {y2}, {x2} {y2}"/>')
    parts.append('<g class="packets"></g>')
    for nid, title, lvl, x, y in DAG_NODES:
        w = nw if nid != "models" else 124
        parts.append(f'<g class="node task is-done" data-id="{nid}" data-level="{lvl}" transform="translate({x} {y})">'
                     f'<rect width="{w}" height="{nh}" rx="8"/><circle class="state" cx="15" cy="{nh / 2}" r="4"/>'
                     f'<text x="27" y="18">{e(title)}</text><text class="sub status" x="27" y="32">success</text></g>')
    # run log
    parts.append('<g class="runlog" transform="translate(0 344)"><rect width="560" height="104" rx="10"/>'
                 '<text class="col-label" x="16" y="24">Run checks</text>')
    for i, line in enumerate(DAG_LOG):
        x, y = 16 + (i % 2) * 272, 52 + (i // 2) * 30
        parts.append(f'<g class="log is-done" transform="translate({x} {y})"><circle class="state" cx="5" cy="-4" r="4"/><text class="sub" x="18" y="0">{e(line)}</text></g>')
    parts.append('</g></svg>')
    return '<div class="flow flow--dag">' + "".join(parts) + '<span class="flow-caption">Illustration · hover a task</span></div>'


RADAR_AXES = ["SQL & modelling", "Python", "Cloud platforms", "Pipelines", "Communication", "Delivery"]
RADAR_ROLE = [0.85, 0.7, 0.75, 0.9, 0.7, 0.8]
RADAR_PROFILES = [  # illustrative only, shown as "Example profile"
    ("Example profile A", [0.9, 0.78, 0.72, 0.95, 0.74, 0.86], 92),
    ("Example profile B", [0.66, 0.92, 0.88, 0.6, 0.58, 0.68], 76),
    ("Example profile C", [0.82, 0.64, 0.9, 0.86, 0.82, 0.78], 88),
]


def radar_svg():
    import math
    cx, cy, R = 196, 236, 116
    n = len(RADAR_AXES)

    def pt(i, v):
        a = -math.pi / 2 + i * 2 * math.pi / n
        return cx + R * v * math.cos(a), cy + R * v * math.sin(a)

    def poly(vals):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, v) for i, v in enumerate(vals)))
    prof = RADAR_PROFILES[0]
    parts = ['<svg viewBox="0 0 560 470" role="img" aria-labelledby="radarTitle radarDesc">',
             '<title id="radarTitle">Matching a candidate to a role brief</title>',
             '<desc id="radarDesc">Illustration with example profiles, not real candidates: a hexagonal skills chart compares a role brief for a senior data engineer with each candidate across SQL and modelling, Python, cloud platforms, pipelines, communication and delivery, alongside a match score and recommendation.</desc>',
             '<defs><radialGradient id="radarGlow"><stop offset="0" stop-color="rgba(34,84,245,.38)"/><stop offset="1" stop-color="rgba(34,84,245,0)"/></radialGradient></defs>',
             f'<circle cx="{cx}" cy="{cy}" r="200" fill="url(#radarGlow)"/>',
             '<text class="col-label" x="0" y="14">Role brief vs candidate</text>']
    for ring in (0.25, 0.5, 0.75, 1):
        parts.append(f'<polygon class="grid" points="{poly([ring] * n)}"/>')
    for i, label in enumerate(RADAR_AXES):
        x, y = pt(i, 1)
        parts.append(f'<line class="grid" x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}"/>')
        lx, ly = pt(i, 1.17)
        anchor = "middle" if abs(lx - cx) < 10 else ("start" if lx > cx else "end")
        parts.append(f'<text class="axis" x="{lx:.1f}" y="{ly + 4:.1f}" text-anchor="{anchor}">{e(label)}</text>')
    parts.append(f'<polygon class="role" points="{poly(RADAR_ROLE)}"/>')
    parts.append(f'<polygon class="cand" points="{poly(prof[1])}"/>')
    parts.append('<g class="cand-dots">' + "".join(f'<circle r="3.2" cx="{x:.1f}" cy="{y:.1f}"/>' for x, y in (pt(i, v) for i, v in enumerate(prof[1]))) + '</g>')
    # side card
    parts.append('<g class="node card-side" transform="translate(396 92)"><rect width="164" height="268" rx="12"/>'
                 '<text class="sub" x="16" y="26">Role brief</text>'
                 '<text x="16" y="46" style="font-size:13.5px;font-weight:600">Senior Data Engineer</text>'
                 '<line class="grid" x1="16" y1="64" x2="148" y2="64"/>'
                 f'<text class="sub cand-name" x="16" y="88">{e(prof[0])}</text>'
                 f'<text class="match" x="16" y="128"><tspan class="match-n">{prof[2]}</tspan><tspan class="match-u" dx="2">%</tspan></text>'
                 '<text class="sub" x="16" y="148">skills match</text>'
                 '<rect class="bar-bg" x="16" y="160" width="142" height="5" rx="2.5"/>'
                 f'<rect class="bar" x="16" y="160" width="{142 * prof[2] / 100:.1f}" height="5" rx="2.5"/>'
                 '<text class="sub strong" x="16" y="192">top · Pipelines</text>'
                 '<text class="sub gap" x="16" y="210">gap · Cloud platforms</text>'
                 '<g class="verdict" transform="translate(16 228)"><rect width="88" height="20" rx="10"/><text x="44" y="14" text-anchor="middle">SHORTLIST</text></g>'
                 '</g>')
    parts.append('<g class="legend" transform="translate(396 392)"><line class="role" x1="0" y1="0" x2="22" y2="0"/><text class="sub" x="30" y="3.5">role brief</text>'
                 '<rect class="cand" x="0" y="14" width="22" height="10" rx="2"/><text class="sub" x="30" y="22.5">candidate</text></g>')
    parts.append('</svg>')
    import json as _json
    data = _json.dumps({"axes": RADAR_AXES, "role": RADAR_ROLE, "profiles": RADAR_PROFILES, "cx": cx, "cy": cy, "r": R})
    return (f"<div class=\"flow flow--radar\" data-radar='{e(data)}'>" + "".join(parts)
            + '<span class="flow-caption">Illustration · example profiles, not real candidates</span></div>')

# ---------------------------------------------------------------- consultancy services
SERVICES = [
    {
        "id": "service-data-strategy", "short": "Strategy & architecture", "icon": "layers",
        "title": "Data Strategy & Architecture",
        "intro": "A target architecture and a phased roadmap, written by the engineers who will build it.",
        "problem": "Data sits in a dozen systems, every new report needs another one-off extract, and nobody can say what the platform should look like in two years or what it will cost to get there.",
        "solution": "We assess what you have, then design the target: warehouse, lakehouse or both, dimensional models, source-to-target mappings and standards for naming, layering and testing. You get a roadmap in phases, each with effort estimates.",
        "tech": ["Snowflake", "Databricks", "Microsoft Fabric", "Azure Synapse", "Amazon Redshift", "SQL Server", "Apache Iceberg", "Delta Lake"],
        "value": "Investment decisions made with the costs, risks and priorities visible before money is spent, and a plan your own team can follow.",
        "outcomes": ["Current-state assessment and target architecture", "Dimensional models and source-to-target mappings", "Prioritised roadmap with effort estimates", "Ownership, definitions and access rules"],
        "links": ["services/data-strategy-consulting-ireland.html", "services/data-warehousing-consulting-ireland.html"],
    },
    {
        "id": "service-etl", "short": "Data engineering & integration", "icon": "pipeline",
        "title": "Data Engineering & Integration",
        "intro": "Reliable ETL/ELT pipelines. This is where most of our experience sits.",
        "problem": "Overnight jobs overrun or fail, full reloads run where incremental loads would do, and the pipelines are understood by one person who is about to leave.",
        "solution": "We build and rescue pipelines in Informatica IICS and PowerCenter, dbt, Airflow, Azure Data Factory and AWS Glue: change data capture, incremental loads, restartability, logging and alerting, and streaming where latency matters.",
        "tech": ["Informatica IICS", "PowerCenter", "dbt", "Apache Airflow", "Azure Data Factory", "AWS Glue", "Fivetran", "Kafka", "Debezium"],
        "value": "Data that arrives on time, loads that recover on their own, and far fewer late-night support calls.",
        "outcomes": ["Shorter batch windows", "Same-day or near-real-time data", "Version-controlled, documented pipelines", "Monitoring and alerting on every load"],
        "links": ["services/etl-elt-consulting-ireland.html", "solutions/informatica-iics-consulting-ireland.html", "solutions/dbt-data-transformation-ireland.html", "services/real-time-analytics-ireland.html"],
    },
    {
        "id": "service-bi", "short": "BI & analytics", "icon": "chart",
        "title": "Business Intelligence & Analytics",
        "intro": "Reporting that finance and operations can reconcile, built on one semantic layer.",
        "problem": "Dozens of overlapping reports, the same metric giving different numbers in different places, and month-end still assembled in spreadsheets.",
        "solution": "We agree metric definitions with finance and the business, build a governed semantic layer, then the Power BI or Tableau dashboards on top, with row-level security and scheduled, tested refreshes.",
        "tech": ["Power BI", "Tableau", "Looker", "Grafana", "dbt Semantic Layer", "Microsoft Fabric"],
        "value": "One number for each metric, in every report, so meetings are spent on decisions instead of reconciling figures.",
        "outcomes": ["Executive and operational dashboards", "A smaller, consolidated report estate", "Automated finance and regulatory reporting", "A shared metric glossary"],
        "links": ["services/business-intelligence-consulting-ireland.html", "solutions/power-bi-consulting-ireland.html", "solutions/tableau-consulting-ireland.html"],
    },
    {
        "id": "service-ml", "short": "AI & machine learning", "icon": "brain",
        "title": "Artificial Intelligence & Machine Learning",
        "intro": "Models built on your own data, measured against a baseline, and run properly in production.",
        "problem": "Promising ideas stay in notebooks, nobody can say whether a model beats the current approach, and the models that did reach production are not monitored.",
        "solution": "A time-boxed proof of concept on your data with an agreed success measure, then MLOps to run it: versioned models, automated deployment and drift monitoring. Our ML work is led by a PhD in Computer Science with published research in machine learning and multimodal AI.",
        "tech": ["Python", "scikit-learn", "XGBoost", "PyTorch", "MLflow", "Databricks ML", "AWS SageMaker", "Azure ML"],
        "value": "Decisions about AI based on measured accuracy and cost, not on a demo.",
        "outcomes": ["Demand, revenue and capacity forecasting", "Anomaly detection for fraud, quality and operations", "Classification and recommendation models", "Audio, video and multimodal models"],
        "links": ["services/machine-learning-ai-consulting-ireland.html", "services/predictive-analytics-ireland.html", "services/mlops-ai-engineering-consulting.html"],
    },
    {
        "id": "service-genai", "short": "Generative AI & automation", "icon": "spark",
        "title": "Generative AI & Intelligent Automation",
        "intro": "Generative AI that is measured, secure and inside your own cloud and permissions.",
        "problem": "Pressure to do something with AI, but no clear use case, and real concerns about wrong answers, data leaving the organisation and running costs.",
        "solution": "Retrieval-augmented assistants over your documents that cite their sources and respect access rights; LLM extraction from invoices, contracts and emails; tool-calling agents with a person approving key steps; and plain-English questions over governed data. Every system is tested against real questions before roll-out.",
        "tech": ["Azure OpenAI", "Amazon Bedrock", "Snowflake Cortex", "Databricks Mosaic AI", "LangChain", "LlamaIndex", "pgvector", "Model Context Protocol"],
        "value": "Hours of manual reading, copying and routing removed, with accuracy you have measured rather than assumed.",
        "outcomes": ["Document assistant with citations", "Automated document extraction and routing", "Evaluation suite and guardrails", "Usage and cost monitoring"],
        "links": ["services/generative-ai-llm-consulting.html", "services/mlops-ai-engineering-consulting.html"],
    },
    {
        "id": "service-optimization", "short": "Governance & quality", "icon": "shield",
        "title": "Data Governance & Quality",
        "intro": "Trustworthy data, clear ownership, and a platform bill that grows no faster than its use.",
        "problem": "Reports break whenever a source system changes, nobody owns the definitions, and the cloud bill keeps rising faster than usage.",
        "solution": "Automated tests on every load, freshness and volume alerts, lineage, and data contracts agreed with source teams. Ownership and access rules aligned with GDPR, plus Snowflake and cloud cost reviews and SQL performance tuning.",
        "tech": ["dbt tests", "Great Expectations", "Elementary", "OpenLineage", "Unity Catalog", "Microsoft Purview"],
        "value": "Problems caught before they reach a dashboard, and a predictable platform cost.",
        "outcomes": ["Data quality test suite with alerts", "Lineage and a usable data catalogue", "Data contracts with source teams", "Cost review with a savings plan"],
        "links": ["services/data-governance-ireland.html", "solutions/snowflake-consulting-ireland.html"],
    },
    {
        "id": "service-modernisation", "short": "Technology modernisation", "icon": "refresh",
        "title": "Technology Modernisation",
        "intro": "Move off legacy platforms in planned waves, with no risky big-bang cutover.",
        "problem": "On-premises warehouses and ETL tools that are expensive to license, hard to staff and unable to support new workloads such as AI.",
        "solution": "Phased migrations: PowerCenter to IICS, Teradata, Oracle or SQL Server to Snowflake or a Databricks lakehouse, SSIS and Synapse to Microsoft Fabric. An inventory, migration waves, automated reconciliation and parallel running until the numbers match.",
        "tech": ["Snowflake", "Databricks", "Microsoft Fabric", "Informatica IICS", "dbt", "Terraform", "AWS", "Azure"],
        "value": "A modern platform without stopping the business, and a clear date for switching the old one off.",
        "outcomes": ["Migration inventory and wave plan", "Automated reconciliation testing", "Parallel run and cutover", "Decommissioning plan for legacy systems"],
        "links": ["services/cloud-data-migration-ireland.html", "solutions/databricks-consulting-ireland.html", "solutions/azure-synapse-consulting-ireland.html"],
    },
]


def explorer():
    tabs, panels = [], []
    for i, s in enumerate(SERVICES):
        sel = "true" if i == 0 else "false"
        tabs.append(f'<button class="explorer-tab" role="tab" id="tab-{s["id"]}" aria-selected="{sel}" aria-controls="{s["id"]}" tabindex="{0 if i == 0 else -1}">'
                    f'<small>{i + 1:02d}</small>{e(s["short"])}</button>')
        chips = "".join(f"<li>{e(t)}</li>" for t in s["tech"])
        outs = "".join(f"<li>{e(o)}</li>" for o in s["outcomes"])
        links = " · ".join(f'<a href="/{p}">{e(landing(p)["name"])}</a>' for p in s["links"])
        panels.append(f"""
            <article class="explorer-panel" role="tabpanel" id="{s["id"]}" aria-labelledby="tab-{s["id"]}"{"" if i == 0 else " hidden"}>
                <div class="panel-head">
                    <div><h3>{e(s["title"])}</h3><p>{e(s["intro"])}</p></div>
                    <span class="card-icon">{icon(s["icon"])}</span>
                </div>
                <div class="panel-body">
                    <div class="panel-cell"><h4>The business problem</h4><p>{e(s["problem"])}</p></div>
                    <div class="panel-cell"><h4>Our solution</h4><p>{e(s["solution"])}</p></div>
                    <div class="panel-cell"><h4>Business value</h4><p>{e(s["value"])}</p></div>
                    <div class="panel-cell"><h4>Typical project outcomes</h4><ul class="ticks">{outs}</ul></div>
                    <div class="panel-cell panel-cell--wide"><h4>Technologies involved</h4><ul class="chips">{chips}</ul></div>
                </div>
                <div class="panel-foot"><p>Go deeper: {links}</p><a class="btn btn--primary btn--sm" href="#contact">Discuss this {ARROW}</a></div>
            </article>""")
    return f"""
        <div class="explorer" data-tabs="vertical">
            <div class="explorer-tabs" role="tablist" aria-label="Consulting services" aria-orientation="vertical">{"".join(tabs)}</div>
            <div class="explorer-panels">{"".join(panels)}</div>
        </div>"""


ARCH = [
    ("01", "Sources", ["ERP", "CRM", "SaaS APIs", "Files", "IoT"],
     "<strong>Sources.</strong> We start with an inventory of every system that holds the data you need, how often it changes and who owns it, because most platform problems begin here."),
    ("02", "Ingestion & integration", ["Informatica", "Fivetran", "ADF", "Kafka", "CDC"],
     "<strong>Ingestion &amp; integration.</strong> Change data capture and incremental loads instead of nightly full reloads, with retries, logging and alerts so failures are noticed and fixed automatically."),
    ("03", "Lakehouse & warehouse", ["Snowflake", "Databricks", "Fabric", "Iceberg"],
     "<strong>Lakehouse &amp; warehouse.</strong> Layered storage (raw, cleaned, modelled) on Snowflake, Databricks or Microsoft Fabric, using open table formats where they keep your data portable."),
    ("04", "Transformation & semantics", ["dbt", "SQL", "Spark", "Semantic layer"],
     "<strong>Transformation &amp; semantics.</strong> Version-controlled, tested transformations in dbt or Spark and a single semantic layer, so every report and AI system uses the same definitions."),
    ("05", "Consumption", ["Power BI", "Tableau", "ML", "GenAI", "APIs"],
     "<strong>Consumption.</strong> Dashboards, machine learning models, generative AI assistants and data products, all served from the same governed data."),
]


def arch_html():
    layers = "".join(
        f'<button class="arch-layer" type="button" aria-pressed="{"true" if i == 2 else "false"}" data-detail="{e(d)}">'
        f'<span class="arch-step">{n}</span><h4>{e(t)}</h4><ul class="chips">{"".join(f"<li>{c}</li>" for c in chips)}</ul></button>'
        for i, (n, t, chips, d) in enumerate(ARCH)
    )
    return f"""
        <div class="arch" data-reveal>
            <div class="arch-layers">{layers}</div>
            <div class="arch-flow" aria-hidden="true"><i></i><i></i><i></i></div>
            <div class="arch-gov"><b>Across every layer</b> Data quality tests · Lineage · Access control &amp; GDPR · Monitoring · CI/CD · Cost management</div>
            <div class="arch-detail"><p>{ARCH[2][3]}</p><a class="btn btn--ghost btn--sm" href="#contact">Review my architecture {ARROW}</a></div>
        </div>"""


PROJECTS = [
    ("modernise", "Modernise", "Data platform health check", "A short, fixed-scope review of your warehouse, pipelines, reporting and cloud bill, with a written report of what is fragile, what costs too much and a prioritised list of fixes.", ["Any stack", "Cost review", "Roadmap"]),
    ("modernise", "Modernise", "PowerCenter to Informatica IICS", "Inventory of mappings and workflows, a migration plan in waves, conversion to Cloud Data Integration, regression testing and parallel running until the numbers match.", ["PowerCenter", "IICS / CDI", "CDC", "Git"]),
    ("modernise", "Modernise", "Legacy warehouse to Snowflake or a lakehouse", "Teradata, Oracle or SQL Server to Snowflake or Databricks: model review, pipeline rebuild in dbt, reconciliation testing and cutover planning.", ["Snowflake", "Databricks", "dbt", "Iceberg"]),
    ("modernise", "Modernise", "Microsoft Fabric and Azure modernisation", "Consolidating Synapse, SSIS and Data Factory estates into Microsoft Fabric, with OneLake storage and Power BI Direct Lake reporting.", ["Microsoft Fabric", "OneLake", "Data Factory"]),
    ("modernise", "Modernise", "Real-time pipelines and CDC", "Replacing overnight batches with streaming or micro-batch loads so dashboards and applications see data within minutes.", ["Kafka", "Debezium", "Snowpipe Streaming"]),
    ("modernise", "Modernise", "Data quality, observability and contracts", "Tests on every load, freshness and volume alerts, lineage, and agreed contracts with source teams so upstream changes stop breaking reports.", ["dbt tests", "Great Expectations", "OpenLineage"]),
    ("reporting", "Reporting", "Finance and regulatory reporting automation", "Replacing manual month-end and regulatory reports with tested pipelines and dashboards that reconcile back to source.", ["Snowflake", "SQL Server", "Power BI", "Tableau"]),
    ("reporting", "Reporting", "Power BI or Tableau consolidation", "Dozens of overlapping reports consolidated into a smaller set on one semantic model, with agreed definitions and row-level security.", ["Power BI", "Tableau", "Semantic layer"]),
    ("reporting", "Reporting", "Snowflake and cloud cost optimisation", "Warehouse sizing, query tuning, clustering and scheduling changes that cut credit and compute spend without slowing anyone down.", ["Snowflake", "Databricks", "AWS", "Azure"]),
    ("ai", "AI", "Generative AI assistant over your documents", "A retrieval-augmented assistant that answers from your policies, contracts or knowledge base, cites its sources and respects access rights.", ["RAG", "Azure OpenAI", "Bedrock", "Evaluation"]),
    ("ai", "AI", "LLM document processing and AI agents", "Structured data from emails, invoices, contracts and PDFs; classification and routing; tool-calling agents with a person approving key steps.", ["LLM APIs", "Structured output", "MCP"]),
    ("ai", "AI", "Natural-language analytics", "Business users ask questions of governed data in plain English, built on a semantic layer so answers match the official reports.", ["Cortex Analyst", "Databricks Genie", "Power BI Copilot"]),
    ("ai", "AI", "Machine learning from prototype to production", "A time-boxed proof of concept on your data, then MLOps to run it reliably: versioned models, automated deployment and drift monitoring.", ["Python", "MLflow", "SageMaker", "Azure ML"]),
    ("ai", "AI", "Forecasting and anomaly detection", "Demand, revenue and capacity forecasts, and anomaly detection for fraud, data quality and operations, with clear accuracy measures.", ["scikit-learn", "Prophet", "XGBoost", "PyTorch"]),
    ("ai", "AI", "Audio, video and multimodal AI", "Models that use sound and images together to tag content, find key moments and improve search and recommendations. This is the area of our PhD research.", ["PyTorch", "Signal processing", "Computer vision"]),
    ("capacity", "Capacity", "Contract data engineer, BI developer or ML engineer", "A senior consultant joins your team for weeks or months, in your tools and stand-ups, to add capacity on a specific programme.", ["Contract", "Day rate", "Remote"]),
]


def projects_html():
    cats = [("all", "All projects"), ("modernise", "Modernise your platform"), ("reporting", "Reporting & analytics"), ("ai", "AI & machine learning"), ("capacity", "Extra capacity")]
    counts = {c: sum(1 for p in PROJECTS if p[0] == c) for c, _ in cats}
    counts["all"] = len(PROJECTS)
    btns = "".join(f'<button class="filter" type="button" data-value="{c}" aria-pressed="{"true" if c == "all" else "false"}">{l}<span class="n">{counts[c]}</span></button>' for c, l in cats)
    cards = "".join(
        f'<article class="card card--hover project" data-cat="{c}"><span class="project-cat">{e(cl)}</span><h3>{e(t)}</h3><p>{e(d)}</p>'
        f'<ul class="chips">{"".join(f"<li>{e(x)}</li>" for x in tags)}</ul></article>'
        for c, cl, t, d, tags in PROJECTS
    )
    return f"""
        <div class="filters" data-filter="project-grid" role="group" aria-label="Filter projects">{btns}<span class="sr-only" aria-live="polite" data-filter-status></span></div>
        <div class="grid grid-4" id="project-grid">{cards}</div>"""


CASES = [
    {
        "id": "case-finance", "sector": "Financial services", "short": "Consolidated reporting",
        "title": "Consolidated reporting for a European financial services firm",
        "tags": ["Snowflake", "ETL pipelines", "Data quality checks", "Tableau"],
        "problem": "Each business unit reported from its own systems. Figures did not agree, and analysts spent weeks every quarter reconciling spreadsheets by hand.",
        "did": "We designed and built a Snowflake data warehouse fed from 12 source systems, with automated pipelines and data quality checks at each load, and Tableau dashboards for executive and operational reporting.",
        "outcomes": ["One agreed set of figures across business units", "Quarterly close cut from 15 days to 5", "Most manual consolidation work removed"],
        "kpi": ("Quarterly close", "15 days", "5 days", 100, 33, "−67%", "time to close the quarter"),
        "link": "services/data-warehousing-consulting-ireland.html",
    },
    {
        "id": "case-etl", "sector": "Multinational enterprise", "short": "ETL modernisation",
        "title": "ETL modernisation for a multinational",
        "tags": ["Informatica IICS", "PowerCenter", "CDC", "Monitoring"],
        "problem": "Overnight batch jobs on on-premises ETL were slow, hard to maintain and could not support same-day reporting.",
        "did": "We migrated the critical workflows to Informatica IICS, replaced full reloads with change data capture and incremental loads, rewrote the slowest transformation logic and added monitoring and alerting.",
        "outcomes": ["Core batch run cut from about 8 hours to 45 minutes", "Key dashboards refreshed during the business day", "Lower infrastructure cost after tuning"],
        "kpi": ("Core batch run", "~8 hours", "45 min", 100, 9.4, "−90%", "core batch duration"),
        "link": "solutions/informatica-iics-consulting-ireland.html",
    },
    {
        "id": "case-media", "sector": "Media & entertainment", "short": "Audio-visual AI tagging",
        "title": "Audio-visual content tagging for a media company",
        "tags": ["Python", "Deep learning", "Audio and video models"],
        "problem": "Content was tagged by hand, which was slow and inconsistent, and the poor metadata held back search and recommendations.",
        "did": "Drawing on our research in multimodal AI, we built models that use both the audio and the video of each piece of content to classify it, flag key moments and feed the recommendation engine.",
        "outcomes": ["Most tagging automated, with people reviewing edge cases", "More consistent metadata across the catalogue", "Better inputs for search and recommendations"],
        "kpi": None,
        "link": "services/machine-learning-ai-consulting-ireland.html",
    },
]


def kpi_html(c):
    if not c["kpi"]:
        return ('<div class="case-quote"><strong>Outcome:</strong> tagging moved from a fully manual process to a model-assisted one, '
                'with people reviewing only the edge cases. We can walk through the approach on a call.</div>')
    label, before, after, bw, aw, delta, what = c["kpi"]
    return f"""<div class="kpi">
            <div class="kpi-row"><div class="kpi-head"><span>{label}: before</span><b>{before}</b></div><div class="kpi-bar"><i style="--v:{bw}%"></i></div></div>
            <div class="kpi-row"><div class="kpi-head"><span>{label}: after</span><b>{after}</b></div><div class="kpi-bar after"><i style="--v:{aw}%"></i></div></div>
            <div class="kpi-delta"><b>{delta}</b><span>{what}</span></div>
        </div>"""


def cases_html(link_prefix=""):
    tabs, panels = [], []
    for i, c in enumerate(CASES):
        sel = i == 0
        tabs.append(f'<button class="case-tab" role="tab" id="tab-{c["id"]}" aria-selected="{"true" if sel else "false"}" aria-controls="{c["id"]}" tabindex="{0 if sel else -1}">'
                    f'<span>{e(c["sector"])}</span><b>{e(c["short"])}</b></button>')
        outs = "".join(f"<li>{e(o)}</li>" for o in c["outcomes"])
        tags = "".join(f"<li>{e(t)}</li>" for t in c["tags"])
        panels.append(f"""
            <article class="case" role="tabpanel" id="{c["id"]}" aria-labelledby="tab-{c["id"]}"{"" if sel else " hidden"}>
                <div class="case-top">
                    <div><span class="case-sector">{e(c["sector"])}</span><h3>{e(c["title"])}</h3><ul class="chips">{tags}</ul></div>
                    {kpi_html(c)}
                </div>
                <div class="case-cols">
                    <div><h4>The problem</h4><p>{e(c["problem"])}</p></div>
                    <div><h4>What we did</h4><p>{e(c["did"])}</p></div>
                    <div><h4>Outcome</h4><ul class="ticks">{outs}</ul><p style="margin:1rem 0 0;font-size:.9rem"><a href="/{c["link"]}">Related: {e(landing(c["link"])["name"])} →</a></p></div>
                </div>
            </article>""")
    return f"""
        <div class="cases" data-tabs>
            <div class="case-tabs" role="tablist" aria-label="Client case studies">{"".join(tabs)}</div>
            <div>{"".join(panels)}</div>
        </div>"""


STACK = [
    ("integration", "Data integration", "Getting data from every source, reliably and incrementally.",
     ["Informatica IICS", "Informatica PowerCenter", "dbt", "Apache Airflow", "Azure Data Factory", "AWS Glue", "Fivetran", "Kafka & Debezium"]),
    ("platforms", "Warehouses & lakehouses", "Where the data lives, modelled and governed.",
     ["Snowflake", "Databricks", "Microsoft Fabric", "Amazon Redshift", "Azure Synapse", "SQL Server", "Teradata & Oracle", "Iceberg & Delta Lake"]),
    ("bi", "BI & visualisation", "Reporting people trust and actually use.",
     ["Power BI", "Tableau", "Looker", "Grafana", "dbt Semantic Layer", "Power BI Copilot"]),
    ("ml", "Machine learning & MLOps", "Models that are versioned, deployed and monitored.",
     ["Python, pandas, scikit-learn", "XGBoost", "PyTorch & TensorFlow", "MLflow", "Databricks ML", "SageMaker & Azure ML"]),
    ("genai", "Generative AI", "Assistants, extraction and agents on your own data.",
     ["Azure OpenAI", "Amazon Bedrock", "Snowflake Cortex", "Databricks Mosaic AI", "LangChain & LlamaIndex", "Vector search (pgvector)", "Model Context Protocol"]),
    ("eng", "Engineering practice", "The habits that keep a platform maintainable.",
     ["Git & CI/CD", "Terraform", "Docker", "Data quality testing", "Lineage & observability", "Cost monitoring"]),
]


def stack_html():
    import math
    c, R, r = 260, 182, 56
    spokes, cats = [], []
    for i, (key, label, *_rest) in enumerate(STACK):
        a = -math.pi / 2 + i * 2 * math.pi / len(STACK)
        x, y = c + R * math.cos(a), c + R * math.sin(a)
        spokes.append(f'<line class="spoke" data-key="{key}" x1="{c}" y1="{c}" x2="{x:.1f}" y2="{y:.1f}"/>')
        words = label.replace(" & ", " &amp; ").split(" ")
        if len(words) > 2:
            lines = [" ".join(words[:len(words) // 2 + (1 if words[len(words) // 2] == "&amp;" else 0)]), " ".join(words[len(words) // 2 + (1 if words[len(words) // 2] == "&amp;" else 0):])]
        else:
            lines = [" ".join(words)] if len(label) < 12 else words
        t = "".join(f'<tspan x="{x:.1f}" dy="{0 if j == 0 else 15}">{w}</tspan>' for j, w in enumerate(lines))
        y0 = y - (len(lines) - 1) * 7.5 + 4
        cats.append(f'<g class="cat" data-key="{key}" role="button" tabindex="0" aria-label="Show {e(label)} tools" aria-pressed="false">'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}"/><text text-anchor="middle" x="{x:.1f}" y="{y0:.1f}">{t}</text></g>')
    svg = (f'<svg viewBox="0 0 520 520" aria-label="Technology ecosystem">'
           f'<circle class="orbit" cx="{c}" cy="{c}" r="{R}"/><circle class="orbit" cx="{c}" cy="{c}" r="{R - 70}"/>'
           + "".join(spokes) +
           f'<circle class="hub-ring" cx="{c}" cy="{c}" r="84"/><circle class="hub" cx="{c}" cy="{c}" r="70"/>'
           f'<text class="hub-sub" x="{c}" y="{c - 8}" text-anchor="middle">YOUR</text>'
           f'<text class="hub-text" x="{c}" y="{c + 12}" text-anchor="middle">data platform</text>'
           + "".join(cats) + '</svg>')
    lists = "".join(
        f'<div class="stack-list stack-panel" data-key="{k}"{"" if i == 0 else " hidden"}><h3>{e(l)}</h3><p>{e(d)}</p>'
        f'<ul class="stack-tools">{"".join(f"<li>{e(t)}</li>" for t in tools)}</ul></div>'
        for i, (k, l, d, tools) in enumerate(STACK)
    )
    return f"""
        <div class="stack" data-stack>
            <div class="stack-orbit" data-reveal>{svg}</div>
            <div>{lists}<p style="margin-top:1.5rem;font-size:.95rem;color:var(--ink-3)">Select a group on the diagram. We work with the tools you already have where we can, and recommend newer ones only when they solve a real problem.</p></div>
        </div>"""


REGIONS = [
    ("United Kingdom", "GMT · same time zone as Ireland", "Same working day as Ireland and a short flight to London for workshops. Much of our experience is in financial services and regulated reporting.", "locations/data-engineering-consultants-uk.html"),
    ("Europe", "CET · full working-day overlap", "An EU-registered company, so contracts, GDPR and VAT reverse-charge invoicing are simple.", "locations/data-analytics-consulting-europe.html"),
    ("USA & Canada", "ET · daily morning overlap", "Overlap with East Coast mornings for stand-ups and reviews, with engineering progressing while your team is offline.", "locations/data-engineering-consultants-usa.html"),
    ("Remote, anywhere", "Agreed overlap hours", "Middle East, Asia-Pacific and elsewhere: agreed overlap hours, written status updates and work in your repositories and cloud accounts.", "locations/remote-data-engineering-consultants.html"),
]


def regions_html():
    return '<div class="grid grid-4">' + "".join(
        f'<a class="card region" href="/{p}" data-reveal style="--d:{i * 0.06:.2f}s"><span class="card-icon">{icon("globe")}</span><h3>{e(t)}</h3><span class="tz">{e(tz)}</span><p>{e(d)}</p><span class="link-arrow">{e(landing(p)["name"])}</span></a>'
        for i, (t, tz, d, p) in enumerate(REGIONS)
    ) + "</div>"


GROUP_INTRO = {
    "Services": "End-to-end data engineering and analytics engagements.",
    "AI & Emerging Tech": "Machine learning, generative AI and the engineering to run them in production.",
    "Technology": "Specialist help on the platforms and tools you already use.",
    "Industries": "How we apply data and AI in specific sectors.",
    "Locations": "Where and how we work with clients.",
}


def hub_html():
    out = []
    for g in GROUP_ORDER:
        links = "".join(f'<li><a href="/{p["path"]}">{e(p["name"])}</a></li>' for p in PAGES if p["group"] == g)
        out.append(f'<div class="hub-group"><h3>{e(g)}</h3><p>{e(GROUP_INTRO[g])}</p><ul class="hub-links">{links}</ul></div>')
    return "".join(out)


WHY = [
    ("users", "Senior practitioners only", "The people who scope your project are the people who build it. No hand-off to a junior team after the sale."),
    ("doc", "A written quote before work starts", "Scope, deliverables, timeline and a fixed price or day rate, agreed before anything begins."),
    ("code", "We work in your environment", "Your repositories, your cloud accounts and your tools, so nothing is locked into our systems."),
    ("cap", "Your team can run it afterwards", "Documentation, code walkthroughs and training are part of every engagement, not an extra."),
    ("building", "An EU-registered company", "Futuresight Analytics Limited is registered in Ireland (company no. 698820), which keeps contracts, GDPR and invoicing simple."),
    ("handshake", "Straight about fit", "If we are not the right people for the work, we will say so on the first call and suggest who might be."),
]


def why_html():
    return '<div class="feature-list">' + "".join(
        f'<div class="feature" data-reveal style="--d:{(i % 2) * 0.06:.2f}s"><span class="card-icon">{icon(ic)}</span><div><h3>{e(t)}</h3><p>{e(d)}</p></div></div>'
        for i, (ic, t, d) in enumerate(WHY)
    ) + "</div>"


INDUSTRY_EXTRA = {
    "industries/financial-services-data-analytics-ireland.html": ("building", "Banks, insurers, asset managers and fintechs."),
    "industries/healthcare-data-analytics-ireland.html": ("shield", "Hospitals, clinics, pharma and medtech."),
    "industries/retail-analytics-ireland.html": ("chart", "Retailers and e-commerce brands."),
    "industries/manufacturing-analytics-ireland.html": ("layers", "Manufacturers and industrial operations."),
    "industries/technology-saas-analytics-ireland.html": ("code", "Software companies and scale-ups."),
}


# ====================================================================== pages
def page_home():
    ld = load_ld("home")
    divisions = f"""
        <div class="divisions" data-reveal>
            <div class="division division--dark">
                <span class="division-tag">01 · Consultancy</span>
                <h3>Data &amp; AI consultancy</h3>
                <p class="lead">Senior engineers who design, build and fix data platforms, reporting and AI, as fixed-scope projects or embedded contract consultants.</p>
                <div class="cols"><ul class="ticks"><li>Data strategy &amp; architecture</li><li>Data engineering &amp; integration</li><li>BI &amp; analytics</li><li>Governance &amp; quality</li></ul>
                <ul class="ticks"><li>AI &amp; machine learning</li><li>Generative AI &amp; automation</li><li>Technology modernisation</li><li>Contract consultants</li></ul></div>
                <div class="btn-row"><a class="btn btn--primary" href="/consultancy/">Explore our consultancy {ARROW}</a><a class="btn btn--ghost" href="/contact/#book">Book a strategy call</a></div>
            </div>
            <div class="division">
                <span class="division-tag">02 · Recruitment</span>
                <h3>Data &amp; AI recruitment</h3>
                <p class="lead">Permanent, contract and contract-to-hire recruitment for data and AI roles, with every candidate technically screened by a practitioner.</p>
                <div class="cols"><ul class="ticks"><li>Data &amp; analytics engineers</li><li>Data architects</li><li>BI developers &amp; analytics leaders</li><li>Snowflake &amp; Informatica specialists</li></ul>
                <ul class="ticks"><li>Data scientists</li><li>ML &amp; MLOps engineers</li><li>AI engineers &amp; researchers</li><li>Data leadership</li></ul></div>
                <div class="btn-row"><a class="btn btn--primary" href="/recruitment/#employers">Find Data &amp; AI talent {ARROW}</a><a class="btn btn--ghost" href="/recruitment/#candidates">I'm a candidate</a></div>
            </div>
        </div>"""
    caps = "".join(
        f'<a class="card" href="/consultancy/#{s["id"]}" data-reveal style="--d:{(i % 4) * 0.05:.2f}s"><span class="card-icon">{icon(s["icon"])}</span><h3>{e(s["title"])}</h3><p>{e(s["intro"])}</p><span class="link-arrow">Explore</span></a>'
        for i, s in enumerate(SERVICES)
    ) + f'<a class="card" href="/recruitment/" data-reveal style="--d:.15s"><span class="card-icon">{icon("users")}</span><h3>Data &amp; AI Recruitment</h3><p>Technically screened data and AI professionals for permanent, contract and leadership roles.</p><span class="link-arrow">Explore</span></a>'
    case_cards = "".join(
        f'<a class="card" href="/case-studies/#{c["id"]}" data-reveal style="--d:{i * 0.06:.2f}s"><span class="card-index">{e(c["sector"])}</span>'
        f'<h3>{e(c["title"])}</h3><p>{e(c["outcomes"][1] if c["kpi"] else c["outcomes"][0])}.</p>'
        + (f'<div class="kpi" style="margin-top:.5rem"><div class="kpi-row"><div class="kpi-head"><span>Before</span><b>{c["kpi"][1]}</b></div><div class="kpi-bar"><i style="--v:{c["kpi"][3]}%"></i></div></div>'
           f'<div class="kpi-row"><div class="kpi-head"><span>After</span><b>{c["kpi"][2]}</b></div><div class="kpi-bar after"><i style="--v:{c["kpi"][4]}%"></i></div></div></div>' if c["kpi"] else
           '<ul class="chips" style="margin-top:.5rem">' + "".join(f"<li>{e(t)}</li>" for t in c["tags"]) + "</ul>")
        + '<span class="link-arrow">Read the case study</span></a>'
        for i, c in enumerate(CASES)
    )
    inds = "".join(
        f'<a class="card" href="/{p["path"]}" data-reveal style="--d:{(i % 3) * 0.05:.2f}s"><span class="card-icon">{icon(INDUSTRY_EXTRA[p["path"]][0])}</span><h3>{e(p["name"])}</h3><p>{e(INDUSTRY_EXTRA[p["path"]][1])}</p><span class="link-arrow">Learn more</span></a>'
        for i, p in enumerate(x for x in PAGES if x["group"] == "Industries")
    ) + f'<a class="card" href="/case-studies/#case-media" data-reveal style="--d:.1s"><span class="card-icon">{icon("spark")}</span><h3>Media &amp; Entertainment</h3><p>Broadcasters, publishers and streaming platforms.</p><span class="link-arrow">See our media work</span></a>'

    body = f"""
    <main id="main">
    <section class="hero">
        <div class="container hero-grid">
            <div>
                <span class="status-pill"><i></i>Data &amp; AI consultancy · Specialist recruitment</span>
                <h1>Engineering the future of <span class="serif">data &amp; AI.</span></h1>
                <p class="lead">We help organisations unlock the full potential of their data through advanced engineering, intelligent analytics, AI innovation and exceptional technical talent.</p>
                <div class="btn-row">
                    <a class="btn btn--primary" href="/consultancy/">Explore our consultancy {ARROW}</a>
                    <a class="btn btn--ghost" href="/recruitment/">Find Data &amp; AI talent</a>
                </div>
                <ul class="hero-note"><li>Registered in Ireland</li><li>Europe, the UK &amp; North America</li><li>Senior practitioners only</li></ul>
            </div>
            {flow_svg()}
        </div>
        <div class="container">{stats_html()}</div>
    </section>
    {marquee()}

    <section class="section" id="services">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">What we do</span><h2>Two specialist services. <span class="serif">One standard of engineering.</span></h2></div>
                <p class="lead">Futuresight Analytics builds data platforms, reporting and AI for organisations that need them to work, and helps the same organisations hire the data and AI people to run them.</p>
            </div>
            {divisions}
        </div>
    </section>

    <section class="section section--mist" id="capabilities">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Capabilities</span><h2>From architecture to production AI</h2><p class="lead">Seven consulting practices and a specialist recruitment desk, all led by people who do the work themselves.</p></div>
            <div class="grid grid-4">{caps}</div>
        </div>
    </section>

    <section class="section section--dark" id="client-work">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Selected client work</span><h2>Measured results, <span class="serif">not slideware</span></h2></div>
                <p class="lead">Client names are withheld under confidentiality agreements. We are happy to walk through the details on a call.</p>
            </div>
            <div class="grid grid-3">{case_cards}</div>
            <p style="margin-top:2rem"><a class="link-arrow" href="/case-studies/">All case studies</a></p>
        </div>
    </section>

    <section class="section" id="industries">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Industries</span><h2>Experience in regulated and data-heavy sectors</h2></div>
                <p class="lead">Our consultants have built data platforms in financial services, technology, media and other regulated industries. <a href="/industries/">See all industries</a>.</p>
            </div>
            <div class="grid grid-3">{inds}</div>
        </div>
    </section>

    <section class="section section--mist" id="why">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Why Futuresight</span><h2>How we are different</h2></div>
            {why_html()}
        </div>
    </section>

    <section class="section" id="contact">
        <div class="container contact-grid">
            <div data-reveal>
                <span class="eyebrow">Contact</span>
                <h2>Tell us what you are working on</h2>
                <p class="lead" style="margin-top:1rem">A project, a contractor or a permanent hire: send a few lines and we will reply within one working day.</p>
                {contact_points(EMAIL_SOLUTIONS, ("Recruitment", EMAIL_TALENT))}
                <p style="margin-top:1.5rem"><a class="link-arrow" href="/contact/#book">Or book a 30-minute strategy call</a></p>
            </div>
            <div class="form-card" data-reveal style="--d:.08s">
                <h3>Send us a message</h3><p>Tell us whether you need consultancy, recruitment or both.</p>
                {home_form()}
            </div>
        </div>
    </section>
    </main>
"""
    html = head(title="Futuresight Analytics | Data & AI Consultancy & Recruitment",
                description="Futuresight Analytics is an Irish data & AI consultancy and recruiter serving clients worldwide: data engineering, BI and ML projects, contractors and talent.",
                path="", jsonld=ld,
                og_description="Data & AI consultancy and specialist recruitment: data platforms, BI, machine learning and generative AI, plus technically screened data talent.") \
        + header() + body + footer()
    write("index.html", html)


def home_form():
    from site_kit import choice, field, form
    p = "home-form"
    fields = "".join([
        field(f"{p}-name", "name", "Name", required=True, auto="name", minlength=2, error="Please enter your name."),
        field(f"{p}-email", "email", "Work email", kind="email", required=True, auto="email", error="Please enter a valid email address."),
        field(f"{p}-company", "company", "Company", auto="organization", full=True),
        choice(f"{p}-topic", "interest", "I'm interested in", ["Consultancy", "Recruitment", "Both", "I'm a candidate"]),
        field(f"{p}-message", "message", "How can we help?", kind="textarea", required=True, full=True, minlength=10,
              placeholder="A few lines about the project, role or question.", error="Please add a few words (at least 10 characters)."),
    ])
    return form(p, segment="home", subject="Website enquiry (home page)", return_path="", fields_html=fields,
                submit="Send message", ok="Thank you. Your message has been sent and we will reply within one working day.",
                note="We reply within one working day.")


def page_consultancy():
    ld = load_ld("consultancy")
    faqs = faqs_from(ld)
    body = f"""
    <main id="main">
    <section class="hero hero--page">
        <div class="container hero-grid">
            <div>
                {breadcrumb_html([("Home", ""), ("Consultancy", "consultancy/")])}
                <span class="status-pill"><i></i>Taking on new projects · Remote across Europe, the UK &amp; North America</span>
                <h1>Data engineering, BI and AI consulting <span class="serif">from senior practitioners</span></h1>
                <p class="lead">We design, build and fix data platforms on Informatica, Snowflake, SQL Server, Power BI and Tableau, and take machine learning and generative AI from prototype to production. Fixed-scope projects or contract consultants, delivered remotely.</p>
                <div class="btn-row"><a class="btn btn--primary" href="#schedule-call">Book a strategy call {ARROW}</a><a class="btn btn--ghost" href="#services">Explore our services</a></div>
                <ul class="hero-note"><li>Fixed-scope projects or contract consultants</li><li>Written quote before any work starts</li><li>Documented handover and training</li></ul>
            </div>
            {dag_svg()}
        </div>
        <div class="container">{stats_html()}</div>
    </section>
    {marquee()}
    {subnav("Consultancy", [("about", "Who we are"), ("services", "Services"), ("architecture", "Architecture"), ("projects", "Projects"), ("how-we-work", "How we work"), ("case-studies", "Client work"), ("tech-stack", "Technology"), ("global", "Regions"), ("faq", "FAQ"), ("contact", "Contact")], ("Book a call", "#schedule-call"))}

    <section class="section" id="about">
        <div class="container split">
            <div class="prose" data-reveal>
                <span class="eyebrow">Who we are</span>
                <h2 style="margin-bottom:1.5rem">A small senior team. <span class="serif">The people who scope it, build it.</span></h2>
                <p class="lead">Futuresight Analytics has been delivering data projects for six years. Our consultants each bring more than 12 years of experience building data platforms in financial services, technology, media and other regulated industries.</p>
                <p>Most of that time has gone into the unglamorous parts that decide whether a platform works: source-to-target mappings, incremental loads, data quality checks, performance tuning and reconciliation with finance. Our machine learning work is grounded in published research, and every engagement ends with documentation and training for the people who will own the result.</p>
                <div class="badge-row" style="margin-top:1.5rem"><span class="badge">Irish company no. 698820</span><span class="badge">Written quote first</span><span class="badge">Work in your repos &amp; cloud</span><span class="badge">Documented handover</span></div>
            </div>
            <div class="fit" data-reveal style="--d:.08s">
                <div class="card"><h3><span style="color:var(--green)">{icon("check", 18)}</span>A good fit if you</h3><ul class="ticks">
                    <li>Need senior data engineering or BI capacity for a defined piece of work</li>
                    <li>Run Informatica, Snowflake, SQL Server, Teradata or Oracle and want to modernise without a big-bang rewrite</li>
                    <li>Have reporting people no longer trust</li>
                    <li>Want a working AI prototype before a larger programme</li></ul></div>
                <div class="card"><h3><span style="color:var(--ink-3)">{icon("arrow", 18)}</span>Probably not a fit if you</h3><ul class="ticks ticks--x">
                    <li>Need 20+ people on a multi-year programme</li>
                    <li>Want a strategy deck without anyone building what it recommends</li>
                    <li>Are looking for the lowest possible day rate rather than senior people</li></ul></div>
            </div>
        </div>
    </section>

    <section class="section section--mist" id="services">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Services</span><h2>Seven practices, <span class="serif">one delivery team</span></h2></div>
                <p class="lead">Choose a practice to see the problem it solves, how we approach it, the technology involved and what you can expect at the end.</p>
            </div>
            {explorer()}
        </div>
    </section>

    <section class="section section--dark" id="architecture">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Reference architecture</span><h2>How the pieces fit together</h2></div>
                <p class="lead">Most engagements touch one or two layers of this picture. Select a layer to see what we do there.</p>
            </div>
            {arch_html()}
        </div>
    </section>

    <section class="section" id="projects">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Typical projects</span><h2>Typical projects</h2></div>
                <p class="lead">The work clients bring to us most often. Each starts with a short call and ends with a written proposal and a fixed quote.</p>
            </div>
            {projects_html()}
            <p style="margin-top:2.5rem"><a class="btn btn--primary" href="#contact">Discuss a project {ARROW}</a></p>
        </div>
    </section>

    <section class="section section--mist" id="how-we-work">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">How we work</span><h2>From first call to handover</h2></div>
            <ol class="steps" style="--n:4" data-reveal>
                <li><h3>A 30-minute call</h3><p>You tell us what is going wrong or what you want to build. If we are not the right people, we will say so.</p><span class="meta">Free · no obligation</span></li>
                <li><h3>Written proposal</h3><p>Scope, deliverables, timeline and a fixed quote or day rate. Nothing starts until you agree it.</p><span class="meta">Within a few working days</span></li>
                <li><h3>Build in short increments</h3><p>We work in your repositories and cloud accounts and show working results every two to three weeks.</p><span class="meta">2–3 week cycles</span></li>
                <li><h3>Handover</h3><p>Documentation, code walkthroughs and training for the people who will run it. Ongoing support is optional.</p><span class="meta">Your team owns it</span></li>
            </ol>
            <div class="card" id="service-training" style="margin-top:3rem;display:grid;grid-template-columns:auto 1fr auto;gap:1.25rem;align-items:center" data-reveal>
                <span class="card-icon" style="margin:0">{icon("cap")}</span>
                <div><h3 style="margin-bottom:.3rem">Training &amp; mentoring</h3><p style="margin:0">Practical sessions for your analysts and engineers on SQL, Python, Power BI, Tableau and machine learning, built around your own data, plus code reviews and pairing.</p></div>
                <a class="btn btn--ghost btn--sm" href="#contact">Ask about training</a>
            </div>
        </div>
    </section>

    <section class="section section--dark" id="case-studies">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Client work</span><h2>Selected client work</h2></div>
                <p class="lead">A few recent engagements. Client names are withheld under confidentiality agreements; we are happy to talk through the details on a call. <a href="/case-studies/">All case studies</a>.</p>
            </div>
            {cases_html()}
        </div>
    </section>

    <section class="section section--mist" id="tech-stack">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Technology</span><h2>Tools we work with</h2></div>
            {stack_html()}
        </div>
    </section>

    <section class="section" id="global">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Where we work</span><h2>Data &amp; AI consultants for clients worldwide</h2></div>
                <p class="lead">We work remotely with companies in Ireland, the UK, continental Europe, North America, the Middle East and beyond, joining your team in your tools on a fixed-scope project or a contract basis.</p>
            </div>
            {regions_html()}
        </div>
    </section>

    <section class="section section--mist" id="expertise">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Expertise</span><h2>Our data &amp; AI consulting expertise</h2><p class="lead">Each page explains what the service covers, how engagements work and answers common questions.</p></div>
            {hub_html()}
        </div>
    </section>

    <section class="section" id="faq">
        <div class="container container--narrow">
            <div class="section-head" data-reveal><span class="eyebrow">FAQ</span><h2>Frequently asked questions</h2></div>
            {faq_html(faqs)}
        </div>
    </section>

    <section class="section section--mist" id="contact">
        <div class="container contact-grid">
            <div data-reveal>
                <span class="eyebrow">Contact</span>
                <h2>Tell us what you are working on</h2>
                <p class="lead" style="margin-top:1rem">Send a few lines about the problem, your tools and your timeline, or book a 30-minute strategy call.</p>
                <ul class="ticks" style="margin-top:1.5rem"><li>We reply within one working day</li><li>The call is free and there is no obligation</li><li>If we are not the right fit, we will tell you and suggest who might be</li></ul>
                {contact_points(EMAIL_SOLUTIONS)}
            </div>
            <div data-reveal style="--d:.08s">
                <div class="form-card"><h3>Start a project</h3><p>Everything you send is confidential.</p>{consult_form("consult-form", "consultancy/")}</div>
            </div>
        </div>
        <div class="container" id="schedule-call">
            <div class="calendly-box" data-reveal>
                <div class="calendly-head"><b>Book a 30-minute strategy call</b><span>Choose a time that suits you. 30 minutes, free, no obligation.</span></div>
                <div class="calendly-inline-widget" data-url="{e(CALENDLY_EMBED)}"></div>
            </div>
        </div>
    </section>
    </main>
"""
    html = head(title="Remote Data & AI Consulting Worldwide | Futuresight",
                description="Senior data engineering, Snowflake, Informatica, Power BI and AI consultants for clients in Europe, the UK, North America and worldwide. Projects or contract.",
                path="consultancy/", jsonld=ld,
                og_title="Futuresight Analytics | Remote Data & AI Consulting Worldwide",
                og_description="Senior data engineering, BI and machine learning consultants. Informatica, Snowflake, Power BI, Tableau. Fixed-scope projects or contract, delivered remotely.") \
        + header("consultancy") + body + footer(("Book a call", "#schedule-call", "calendar"))
    write("consultancy/index.html", html)


# ---------------------------------------------------------------- recruitment
ROLES = [
    ("engineering", "Data Engineer", "Builds and runs batch and streaming pipelines, warehouses and lakehouses.", ["SQL", "Python", "Spark", "Airflow", "dbt", "Kafka", "*Apache Iceberg", "*Delta Lake", "*Flink"]),
    ("engineering", "Analytics Engineer", "Models clean, tested data and the metrics layer behind reporting.", ["dbt", "SQL", "Snowflake", "BigQuery", "*dbt Semantic Layer", "*Dagster", "*Data contracts"]),
    ("engineering", "Snowflake Specialist", "Designs, migrates and tunes Snowflake platforms, including AI workloads.", ["Snowflake", "Snowpark", "dbt", "*Cortex AI", "*Dynamic Tables", "*Iceberg tables"]),
    ("engineering", "Informatica Specialist", "Builds IDMC integrations and migrates PowerCenter estates to the cloud.", ["IICS / CDI", "PowerCenter", "CDC", "Data quality", "*IDMC migration", "*CLAIRE GPT"]),
    ("leadership", "Data Architect", "Owns the target architecture, data models and standards.", ["Snowflake", "Databricks", "Data modelling", "*Microsoft Fabric", "*Unity Catalog", "*Open table formats", "*Data mesh"]),
    ("analytics", "BI Developer", "Builds semantic models and dashboards people trust.", ["Power BI", "DAX", "Tableau", "Looker", "*Fabric Direct Lake", "*Copilot in Power BI"]),
    ("analytics", "Analytics Lead / Head of Analytics", "Leads analysts and owns metrics and experimentation.", ["Analytics strategy", "Experimentation", "Stakeholders", "*Semantic layers", "*AI-assisted analytics"]),
    ("ai", "Data Scientist", "Statistical modelling, experimentation and forecasting.", ["Python", "SQL", "scikit-learn", "XGBoost", "*Causal inference", "*Time-series foundation models"]),
    ("ai", "Machine Learning / MLOps Engineer", "Takes models into production and keeps them healthy.", ["PyTorch", "MLflow", "SageMaker", "Kubernetes", "*Vertex AI", "*Feature stores", "*Model monitoring"]),
    ("ai", "AI Engineer", "Builds LLM applications, retrieval systems and AI agents.", ["LLM APIs", "RAG", "Vector databases", "*AI agents", "*MCP", "*LangGraph", "*LLM evaluation", "*Guardrails"]),
    ("ai", "AI Researcher", "Deep learning, NLP, vision or multimodal research.", ["PyTorch", "JAX", "Transformers", "*Fine-tuning (LoRA)", "*Multimodal models", "Publications"]),
    ("leadership", "Head of Data / Data Leadership", "Builds the team, the platform strategy and governance.", ["Strategy", "Data governance", "Team building", "*AI governance", "*EU AI Act readiness", "*Data products"]),
]

MODELS = [
    ("Permanent", "Most common", "Full-time hires for long-term roles. We calibrate the role, search, screen technically and manage the process through to offer.", "Core team members and long-term capability."),
    ("Contract", "Fast start", "Experienced contractors for defined programmes, often people we already know and have seen deliver.", "Migrations, deadlines and specialist skills."),
    ("Contract-to-hire", "Low risk", "Start on a contract and convert to permanent once both sides are sure it is the right fit.", "New roles, new technology or uncertain scope."),
    ("Executive & leadership", "Discreet search", "Confidential searches for data and AI leaders, assessed on both technical depth and leadership.", "Heads of Data, Analytics and AI; platform leads."),
]


def roles_html():
    cats = [("all", "All roles"), ("engineering", "Engineering"), ("analytics", "Analytics & BI"), ("ai", "Data science & AI"), ("leadership", "Architecture & leadership")]
    btns = "".join(f'<button class="filter" type="button" data-value="{c}" aria-pressed="{"true" if c == "all" else "false"}">{l}</button>' for c, l in cats)
    rows = "".join(
        f'<div class="role-row" data-cat="{c}"><h3>{e(r)}</h3><p>{e(d)}</p><ul class="chips">{"".join(f'<li class="chip--new">{e(t[1:])}</li>' if t.startswith("*") else f"<li>{e(t)}</li>" for t in tech)}</ul></div>'
        for c, r, d, tech in ROLES
    )
    return f"""
        <div class="filters" data-filter="role-table" role="group" aria-label="Filter roles">{btns}<span class="sr-only" aria-live="polite" data-filter-status></span></div>
        <div class="roles" id="role-table" data-reveal><div class="role-row role-head" aria-hidden="true"><span>Role</span><span>What they do</span><span>Typical technologies <em class="chip-key">● newer tech</em></span></div>{rows}</div>"""


def page_recruitment():
    ld = load_ld("recruitment")
    faqs = faqs_from(ld)
    models = "".join(
        f'<div class="card" data-reveal style="--d:{i * 0.05:.2f}s"><h3>{e(t)} <small>{e(tag)}</small></h3><p>{e(d)}</p><p class="best"><strong>Best for:</strong> {e(b)}</p></div>'
        for i, (t, tag, d, b) in enumerate(MODELS)
    )
    score = [("SQL & data modelling", 90), ("Pipeline engineering", 80), ("Cloud platforms", 80), ("Communication", 90)]
    scorecard = "".join(
        f'<div class="kpi-row"><div class="kpi-head"><span>{e(n)}</span><b>{v / 20:.1f} / 5</b></div><div class="kpi-bar after"><i style="--v:{v}%"></i></div></div>'
        for n, v in score
    )
    body = f"""
    <main id="main">
    <section class="hero hero--page">
        <div class="container hero-grid">
            <div>
            {breadcrumb_html([("Home", ""), ("Recruitment", "recruitment/")])}
            <span class="status-pill"><i></i>Specialist Data &amp; AI recruitment · Permanent, contract &amp; contract-to-hire</span>
            <h1 style="max-width:22ch">Connecting exceptional <span class="serif">Data &amp; AI talent</span> with ambitious organisations</h1>
            <p class="lead">We recruit data engineers, analytics engineers, architects, BI developers, data scientists and AI engineers, and every candidate is technically assessed by a data practitioner before you meet them.</p>
            </div>
            {radar_svg()}
        </div>
        <div class="container">
            <div class="paths">
                <a class="path" href="#employers"><span class="card-icon">{icon("building")}</span><span><span class="path-label">Employers</span><b>Find exceptional Data &amp; AI professionals</b><span>Request a shortlist for a permanent, contract or leadership role.</span></span><span class="go" aria-hidden="true">→</span></a>
                <a class="path" href="#candidates"><span class="card-icon">{icon("user")}</span><span><span class="path-label">Candidates</span><b>Discover opportunities in Data, Analytics &amp; AI</b><span>Register once and hear about roles that match your experience.</span></span><span class="go" aria-hidden="true">→</span></a>
            </div>
        </div>
    </section>
    {subnav("Recruitment", [("employers", "Employers"), ("models", "Hiring models"), ("roles", "Roles"), ("assessment", "Assessment"), ("process", "Process"), ("hire", "Request a shortlist"), ("candidates", "Candidates"), ("faq", "FAQ")], ("Request a shortlist", "#hire"))}

    <section class="section" id="employers">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">For employers</span><h2>Hire people who have <span class="serif">already done the work</span></h2></div>
                <p class="lead">Generalist recruiters match keywords. We are a data and AI consultancy as well as a recruiter, so the people assessing your candidates build data platforms and models themselves.</p>
            </div>
            <div class="feature-list">
                <div class="feature" data-reveal><span class="card-icon">{icon("search")}</span><div><h3>Practitioner-led screening</h3><p>Candidates are interviewed by senior data engineers and data scientists, so technical gaps show up before you spend time on interviews.</p></div></div>
                <div class="feature" data-reveal style="--d:.06s"><span class="card-icon">{icon("users")}</span><div><h3>A bench of trusted contractors</h3><p>We stay in touch with contractors who have delivered on Snowflake, Databricks, Informatica, Power BI and machine learning projects.</p></div></div>
                <div class="feature" data-reveal><span class="card-icon">{icon("doc")}</span><div><h3>Transparent process</h3><p>Scorecards, interview notes and technical assessment summaries are shared within 48 hours, so you stay in control.</p></div></div>
                <div class="feature" data-reveal style="--d:.06s"><span class="card-icon">{icon("clock")}</span><div><h3>Shortlists within 72 hours</h3><p>For priority roles we aim to send a calibrated shortlist, with availability, rates and notes, within 72 hours.</p></div></div>
            </div>
        </div>
    </section>

    <section class="section section--mist" id="models">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Hiring models</span><h2>Permanent, contract, contract-to-hire and leadership</h2></div>
            <div class="grid grid-4 hire-models">{models}</div>
        </div>
    </section>

    <section class="section" id="roles">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Roles &amp; technologies</span><h2>Roles we recruit</h2></div>
                <p class="lead">Data and AI roles only, from individual contributors to leadership. Filter by family to see the roles and the technologies we assess.</p>
            </div>
            {roles_html()}
        </div>
    </section>

    <section class="section section--dark" id="assessment">
        <div class="container split split--center">
            <div data-reveal>
                <span class="eyebrow">Technical assessment</span>
                <h2>Assessed by engineers, <span class="serif">not keyword filters</span></h2>
                <ol class="steps steps--v" style="margin-top:2.5rem">
                    <li><h3>Practitioner interview</h3><p>A conversation with a senior data engineer or data scientist about real projects, trade-offs and the mistakes they learned from.</p></li>
                    <li><h3>Practical exercise or portfolio review</h3><p>A short challenge matched to your stack, or a review of work the candidate can share.</p></li>
                    <li><h3>Written scorecard</h3><p>Strengths, gaps and our recommendation against your brief, shared with you before interviews.</p></li>
                </ol>
            </div>
            <div class="card" style="padding:2rem" data-reveal>
                <span class="eyebrow" style="margin-bottom:.4rem">Illustrative scorecard</span>
                <h3 style="margin-bottom:.3rem">Senior Data Engineer</h3>
                <p style="font-size:.88rem;color:var(--on-dark-3)">Example of the format only, not a real candidate.</p>
                <div class="kpi" style="margin-top:1.2rem">{scorecard}</div>
                <div style="margin-top:1.5rem;padding-top:1.2rem;border-top:1px solid var(--rule-dark);display:flex;justify-content:space-between;gap:1rem;font-size:.9rem"><span>Recommendation</span><b style="color:#6ee7b7;font-weight:500">Proceed to interview</b></div>
            </div>
        </div>
    </section>

    <section class="section" id="process">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Our process</span><h2>From brief to signed offer</h2></div>
            <ol class="steps" style="--n:5" data-reveal>
                <li><h3>Role calibration</h3><p>A 45-minute call to agree what the person needs to deliver, your stack, seniority and how your team works.</p></li>
                <li><h3>Search</h3><p>Our network, referrals and targeted search for people with the specific experience you need.</p></li>
                <li><h3>Technical screening</h3><p>Practitioner interviews and exercises, so you only meet pre-qualified candidates.</p></li>
                <li><h3>Shortlist</h3><p>A curated shortlist with availability, rates and interview notes. Within 72 hours for priority roles.</p></li>
                <li><h3>Interview to offer</h3><p>We manage scheduling, feedback and the offer, and keep both sides informed throughout.</p></li>
            </ol>
        </div>
    </section>

    <section class="section section--mist" id="hire">
        <div class="container contact-grid">
            <div data-reveal>
                <span class="eyebrow">Employers</span>
                <h2>Request a talent shortlist</h2>
                <p class="lead" style="margin-top:1rem">Tell us about the role. A specialist recruiter, backed by a data practitioner, will reply within one working day.</p>
                {contact_points(EMAIL_TALENT)}
            </div>
            <div class="form-card" data-reveal style="--d:.08s"><h3>Hiring brief</h3><p>The more detail you share, the better the shortlist.</p>{employer_form("employer-form", "recruitment/")}</div>
        </div>
    </section>

    <section class="section" id="candidates">
        <div class="container">
            <div class="candidate-band" data-reveal>
                <div>
                    <span class="eyebrow">For candidates</span>
                    <h2>Discover opportunities in Data, Analytics &amp; AI</h2>
                    <p class="lead" style="margin:1rem 0 1.75rem">Register once and we will get in touch when a permanent or contract role matches your experience.</p>
                    <ul class="ticks">
                        <li>Data engineering, analytics, BI, data science and AI roles</li>
                        <li>Conversations with people who understand your work</li>
                        <li>We ask before sharing your details with any employer</li>
                        <li>Honest feedback on how your profile reads to hiring managers</li>
                    </ul>
                </div>
                <div class="form-card"><h3>Register as a candidate</h3><p>Takes about two minutes.</p>{candidate_form("candidate-form", "recruitment/")}</div>
            </div>
        </div>
    </section>

    <section class="section section--mist" id="faq">
        <div class="container container--narrow">
            <div class="section-head" data-reveal><span class="eyebrow">FAQ</span><h2>Data recruitment FAQs</h2></div>
            {faq_html(faqs)}
        </div>
    </section>
    {cta_band('Need a delivered project <span class="serif">rather than a hire?</span>', "Our consultancy designs and builds data platforms, reporting and AI, as fixed-scope projects or with contract consultants.", ("Explore our consultancy", "/consultancy/"), ("Book a strategy call", "/contact/#book"))}
    </main>
"""
    html = head(title="Data & AI Recruitment Ireland | Futuresight Analytics",
                description="Data & AI recruitment in Ireland and Europe. Contract and permanent data engineers, BI developers, data scientists and ML engineers. Shortlists in 72 hours.",
                path="recruitment/", jsonld=ld,
                og_title="Futuresight Analytics | Data & AI Recruitment",
                og_description="Hire technically screened data engineers, analytics leaders and AI specialists, or register as a candidate for data and AI roles.") \
        + header("recruitment", ("Request a shortlist", "/recruitment/#hire")) + body + footer(("Send a brief", "#hire", "mail"))
    write("recruitment/index.html", html)


# ---------------------------------------------------------------- industries
def page_industries():
    inds = [p for p in PAGES if p["group"] == "Industries"]
    cards = "".join(
        f"""<article class="card" data-reveal style="--d:{(i % 2) * 0.06:.2f}s">
                <span class="card-icon">{icon(INDUSTRY_EXTRA[p["path"]][0])}</span>
                <h3>{e(p["name"])}</h3><p>{e(p["lead"])}</p>
                <ul class="ticks" style="margin-bottom:1.2rem">{"".join(f"<li>{e(d)}</li>" for d in p["deliver"][:3])}</ul>
                <a class="link-arrow" href="/{p["path"]}">{e(p["name"])} in detail</a>
            </article>"""
        for i, p in enumerate(inds)
    ) + f"""<article class="card" data-reveal style="--d:.06s">
                <span class="card-icon">{icon("spark")}</span>
                <h3>Media &amp; Entertainment</h3><p>Content intelligence for broadcasters, publishers and streaming platforms, drawing on our research in audio, video and multimodal AI.</p>
                <ul class="ticks" style="margin-bottom:1.2rem"><li>Automated content tagging from audio and video</li><li>Key-moment detection and richer metadata</li><li>Better inputs for search and recommendations</li></ul>
                <a class="link-arrow" href="/case-studies/#case-media">Read the media case study</a>
            </article>"""
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/{p['path']}", "name": p["name"]} for i, p in enumerate(inds)]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": f"{SITE}/industries/#webpage", "url": f"{SITE}/industries/", "name": "Industries we serve | Futuresight Analytics",
         "description": "Data engineering, BI and AI for financial services, healthcare, retail, manufacturing, technology and media organisations.",
         "inLanguage": "en-IE", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "dateModified": TODAY,
         "mainEntity": {"@type": "ItemList", "itemListElement": items}},
        breadcrumb_ld([("Home", ""), ("Industries", "industries/")]),
    ]}
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html([("Home", ""), ("Industries", "industries/")])}
            <span class="eyebrow">Industries</span>
            <h1>Data &amp; AI for <span class="serif">regulated and data-heavy</span> industries</h1>
            <p class="lead">The engineering is similar everywhere; the definitions, regulations and stakeholders are not. Our consultants bring sector experience from financial services, technology, media and other regulated industries.</p>
        </div>
    </section>
    <section class="section">
        <div class="container">
            <div class="grid grid-2">{cards}</div>
        </div>
    </section>
    <section class="section section--mist">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">In every sector</span><h2>The same foundations</h2><p class="lead">Whatever the industry, the work rests on the same practices: one agreed set of definitions, tested pipelines, access rules that satisfy GDPR and your regulators, and a handover your team can run.</p></div>
            {why_html()}
        </div>
    </section>
    {cta_band('Working in a sector <span class="serif">not listed here?</span>', "Tell us about your data and the decisions it needs to support. If we are not the right fit, we will say so.", ("Book a strategy call", "/contact/#book"), ("Explore our consultancy", "/consultancy/"))}
    </main>
"""
    html = head(title="Industries We Serve | Data & AI Consulting | Futuresight Analytics",
                description="Data engineering, BI and AI consulting for financial services, healthcare, retail, manufacturing, technology and media organisations across Europe, the UK and North America.",
                path="industries/", jsonld=ld) + header("industries") + body + footer()
    write("industries/index.html", html)


# ---------------------------------------------------------------- case studies
def page_cases():
    blocks = []
    for i, c in enumerate(CASES):
        tags = "".join(f"<li>{e(t)}</li>" for t in c["tags"])
        outs = "".join(f"<li>{e(o)}</li>" for o in c["outcomes"])
        blocks.append(f"""
    <section class="section{" section--mist" if i % 2 else ""}" id="{c["id"]}">
        <div class="container split">
            <div data-reveal>
                <span class="eyebrow">{i + 1:02d} · {e(c["sector"])}</span>
                <h2 style="font-size:clamp(1.7rem,3vw,2.4rem);margin-bottom:1.2rem">{e(c["title"])}</h2>
                <ul class="chips" style="margin-bottom:2rem">{tags}</ul>
                <h3 style="margin-bottom:.5rem">The problem</h3><p>{e(c["problem"])}</p>
                <h3 style="margin:1.6rem 0 .5rem">What we did</h3><p>{e(c["did"])}</p>
                <p style="margin-top:1.6rem"><a class="link-arrow" href="/{c["link"]}">{e(landing(c["link"])["name"])}</a></p>
            </div>
            <div class="kpi-card" data-reveal style="--d:.08s">
                <span class="eyebrow">Outcome</span>
                {kpi_html(c)}
                <ul class="ticks" style="margin-top:1.75rem">{outs}</ul>
            </div>
        </div>
    </section>""")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": f"{SITE}/case-studies/#webpage", "url": f"{SITE}/case-studies/", "name": "Case studies | Futuresight Analytics",
         "description": "Anonymised data and AI client case studies: consolidated financial reporting on Snowflake, Informatica ETL modernisation and multimodal AI content tagging.",
         "inLanguage": "en-IE", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "dateModified": TODAY},
        breadcrumb_ld([("Home", ""), ("Case Studies", "case-studies/")]),
    ]}
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html([("Home", ""), ("Case Studies", "case-studies/")])}
            <span class="eyebrow">Case studies</span>
            <h1>Selected client work, <span class="serif">with the numbers</span></h1>
            <p class="lead">Three recent engagements across financial services, enterprise data integration and media. Client names are withheld under confidentiality agreements; we are happy to talk through the details on a call.</p>
            <ul class="hero-note">{"".join(f'<li><a href="#{c["id"]}" style="color:inherit">{e(c["short"])}</a></li>' for c in CASES)}</ul>
        </div>
    </section>
    {"".join(blocks)}
    <section class="section section--rule">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">More of our work</span><h2>Typical projects</h2></div>
                <p class="lead">Beyond these case studies, see the projects clients bring to us most often, from platform health checks to generative AI in production.</p>
            </div>
            <div class="btn-row"><a class="btn btn--primary" href="/consultancy/#projects">See typical projects {ARROW}</a><a class="btn btn--ghost" href="/consultancy/#services">Our services</a></div>
        </div>
    </section>
    {cta_band('Facing a similar <span class="serif">problem?</span>', "A free 30-minute call is usually enough to tell whether we can help and what it would involve.", ("Book a strategy call", "/contact/#book"), ("Send an enquiry", "/contact/"))}
    </main>
"""
    html = head(title="Data & AI Case Studies | Futuresight Analytics",
                description="Anonymised client case studies: Snowflake financial reporting (quarterly close 15 to 5 days), Informatica IICS ETL modernisation (8 hours to 45 minutes) and multimodal AI tagging.",
                path="case-studies/", jsonld=ld) + header("case-studies") + body + footer()
    write("case-studies/index.html", html)


# ---------------------------------------------------------------- about
def page_about():
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "AboutPage", "@id": f"{SITE}/about/#webpage", "url": f"{SITE}/about/", "name": "About Futuresight Analytics",
         "description": "Futuresight Analytics Limited is an Irish data and AI consultancy and specialist recruiter, in business for six years, with senior consultants who each bring 12+ years of experience.",
         "inLanguage": "en-IE", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "mainEntity": {"@id": ORG_ID}, "dateModified": TODAY},
        breadcrumb_ld([("Home", ""), ("About", "about/")]),
    ]}
    facts = [("Legal name", "Futuresight Analytics Limited"), ("Registered", "Ireland, company no. 698820"), ("In business", "Six years"),
             ("What we do", "Data & AI consultancy and specialist recruitment"), ("Where we work", "Ireland, the UK, Europe, North America and remotely worldwide"),
             ("Consulting enquiries", f'<a href="mailto:{EMAIL_SOLUTIONS}">{EMAIL_SOLUTIONS}</a>'), ("Recruitment", f'<a href="mailto:{EMAIL_TALENT}">{EMAIL_TALENT}</a>')]
    facts_html = "".join(f'<div class="role-row" style="grid-template-columns:minmax(150px,.6fr) 1.4fr;padding:1rem 1.4rem"><h3 style="font-size:.85rem;font-family:var(--mono);font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3)">{k}</h3><p style="color:var(--ink)">{v}</p></div>' for k, v in facts)
    team = [("pipeline", "Data engineering", "Senior engineers with 12+ years each on Informatica, Snowflake, SQL Server, Teradata, dbt and Airflow, mostly in financial services and other regulated industries."),
            ("chart", "Business intelligence", "Power BI and Tableau specialists who start from metric definitions agreed with finance, not from the chart."),
            ("brain", "Machine learning & AI research", "Led by a PhD in Computer Science with published research in machine learning, deep learning, signal processing and multimodal AI."),
            ("cap", "Teaching & mentoring", "We have taught university courses and mentored data professionals, which is why handover and training are part of every engagement.")]
    team_html = "".join(f'<div class="card" data-reveal style="--d:{i * 0.05:.2f}s"><span class="card-icon">{icon(ic)}</span><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (ic, t, d) in enumerate(team))
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html([("Home", ""), ("About", "about/")])}
            <span class="eyebrow">About us</span>
            <h1>A senior data &amp; AI team, <span class="serif">registered in Ireland</span></h1>
            <p class="lead">Futuresight Analytics Limited is a data and AI consultancy and specialist recruitment firm. For six years we have built data platforms, reporting and AI for organisations in Europe, the UK and North America, and helped them hire the people to run them.</p>
            {stats_html()}
        </div>
    </section>
    <section class="section">
        <div class="container split">
            <div class="prose" data-reveal>
                <span class="eyebrow">Our story</span>
                <h2 style="margin-bottom:1.5rem">Built by practitioners, <span class="serif">for people who need it to work</span></h2>
                <p class="lead">Too many data projects are sold by one team and delivered by another. At Futuresight Analytics, the people who scope your project are the people who build it.</p>
                <p>Most of our experience has gone into the parts that decide whether a data platform works: source-to-target mappings, incremental loads, data quality checks, performance tuning and reconciliation with finance. On top of that foundation we build reporting, machine learning and, increasingly, generative AI.</p>
                <p>Because we do the engineering ourselves, we also know what good looks like in a candidate. That is why we offer specialist recruitment alongside consultancy: the same practitioners who build platforms assess the people who will run them.</p>
            </div>
            <div data-reveal style="--d:.08s">
                <div class="roles">{facts_html}</div>
            </div>
        </div>
    </section>
    <section class="section section--mist" id="team">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Our people</span><h2>Who you will work with</h2><p class="lead">A small team of senior specialists. We introduce the individual consultants for each engagement during scoping.</p></div>
            <div class="grid grid-4">{team_html}</div>
        </div>
    </section>
    <section class="section" id="principles">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">How we work</span><h2>Our principles</h2></div>
            {why_html()}
        </div>
    </section>
    <section class="section section--mist" id="where">
        <div class="container">
            <div class="section-head" data-reveal><span class="eyebrow">Where we work</span><h2>Remote-first, across time zones</h2></div>
            {regions_html()}
        </div>
    </section>
    {cta_band('Let us talk about <span class="serif">your data.</span>', "Whether you need a project delivered or a person hired, a short call is the quickest way to find out if we can help.", ("Book a strategy call", "/contact/#book"), ("Contact us", "/contact/"))}
    </main>
"""
    html = head(title="About Futuresight Analytics | Irish Data & AI Consultancy",
                description="Futuresight Analytics Limited (Irish company no. 698820): a senior data and AI consultancy and specialist recruiter, in business for six years, serving Europe, the UK and North America.",
                path="about/", jsonld=ld) + header("about") + body + footer()
    write("about/index.html", html)


# ---------------------------------------------------------------- contact
def page_contact():
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "ContactPage", "@id": f"{SITE}/contact/#webpage", "url": f"{SITE}/contact/", "name": "Contact Futuresight Analytics",
         "description": "Start a data or AI project, request a recruitment shortlist, register as a candidate or book a 30-minute strategy call.",
         "inLanguage": "en-IE", "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": ORG_ID}, "dateModified": TODAY},
        breadcrumb_ld([("Home", ""), ("Contact", "contact/")]),
    ]}
    panes = [("project", "Start a project", "Consultancy enquiry", "Tell us about the problem, your tools and your timeline.", consult_form("contact-project", "contact/")),
             ("hire", "Hire talent", "Recruitment brief", "Tell us about the role and we will send a shortlist.", employer_form("contact-hire", "contact/")),
             ("candidate", "I'm a candidate", "Register as a candidate", "Hear about data and AI roles that match your experience.", candidate_form("contact-candidate", "contact/"))]
    tabs = "".join(f'<button type="button" role="tab" id="tab-{k}" aria-controls="{k}" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}">{e(t)}</button>' for i, (k, t, *_r) in enumerate(panes))
    pane_html = "".join(f'<div class="form-pane" role="tabpanel" id="{k}" aria-labelledby="tab-{k}"{"" if i == 0 else " hidden"}><h3>{e(h)}</h3><p>{e(p)}</p>{f}</div>' for i, (k, _t, h, p, f) in enumerate(panes))
    body = f"""
    <main id="main">
    <section class="hero hero--page hero--compact">
        <div class="container">
            {breadcrumb_html([("Home", ""), ("Contact", "contact/")])}
            <span class="eyebrow">Contact</span>
            <h1>Let us talk about <span class="serif">your data &amp; AI</span></h1>
            <p class="lead">Start a project, request a shortlist, register as a candidate or book a 30-minute strategy call. We reply within one working day.</p>
        </div>
    </section>
    <section class="section">
        <div class="container contact-grid">
            <div data-reveal>
                <span class="eyebrow">Reach us directly</span>
                <h2 style="font-size:clamp(1.6rem,2.6vw,2.1rem)">Speak to a specialist</h2>
                <ul class="contact-points">
                    <li><a href="tel:+353899776644"><span class="card-icon">{icon("phone", 18)}</span><span><small>Call</small><b>+353 89 977 6644</b></span></a></li>
                    <li><a href="https://wa.me/353899776644" target="_blank" rel="noopener noreferrer"><span class="card-icon">{icon("whatsapp", 18)}</span><span><small>WhatsApp</small><b>Message us on WhatsApp</b></span></a></li>
                    <li><a href="mailto:{EMAIL_SOLUTIONS}"><span class="card-icon">{icon("mail", 18)}</span><span><small>Consulting projects</small><b>{EMAIL_SOLUTIONS}</b></span></a></li>
                    <li><a href="mailto:{EMAIL_TALENT}"><span class="card-icon">{icon("users", 18)}</span><span><small>Recruitment &amp; candidates</small><b>{EMAIL_TALENT}</b></span></a></li>
                    <li><a href="https://www.linkedin.com/company/105539261/" target="_blank" rel="noopener"><span class="card-icon">{icon("linkedin", 16)}</span><span><small>LinkedIn</small><b>Futuresight Analytics</b></span></a></li>
                </ul>
                <div class="card" style="margin-top:1.5rem;background:var(--mist)"><h3 style="font-size:1rem">Futuresight Analytics Limited</h3><p style="margin:0;font-size:.93rem">Registered in Ireland, company no. 698820. We work remotely with clients in Ireland, the UK, Europe and North America, and travel for workshops and key milestones.</p></div>
            </div>
            <div class="form-card" data-reveal style="--d:.08s" data-tabs>
                <div class="form-switch" role="tablist" aria-label="Type of enquiry">{tabs}</div>
                {pane_html}
            </div>
        </div>
    </section>
    <section class="section section--mist" id="book">
        <div class="container">
            <div class="section-head section-head--split" data-reveal>
                <div><span class="eyebrow">Book a strategy call</span><h2>30 minutes with a senior consultant</h2></div>
                <p class="lead">Free and without obligation. Bring the problem; we will tell you honestly whether and how we can help.</p>
            </div>
            <div class="calendly-box" data-reveal>
                <div class="calendly-head"><b>Choose a time</b><span>30 minutes · Free · Times shown in your time zone</span></div>
                <div class="calendly-inline-widget" data-url="{e(CALENDLY_EMBED)}"></div>
            </div>
        </div>
    </section>
    </main>
"""
    html = head(title="Contact Futuresight Analytics | Data & AI Consultancy & Recruitment",
                description="Contact Futuresight Analytics: start a data or AI project, request a recruitment shortlist, register as a candidate, or book a free 30-minute strategy call.",
                path="contact/", jsonld=ld) + header("contact") + body + footer(("Book a call", "#book", "calendar"))
    write("contact/index.html", html)


# ---------------------------------------------------------------- sitemap + main
MAIN_PATHS = ["", "consultancy/", "recruitment/", "industries/", "case-studies/", "about/", "contact/"]


def sitemap():
    rows = "".join(f"  <url>\n    <loc>{SITE}/{p}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>\n" for p in MAIN_PATHS)
    write("sitemap_pages.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


def main():
    page_home()
    page_consultancy()
    page_recruitment()
    page_industries()
    page_cases()
    page_about()
    page_contact()
    sitemap()
    print(f"Built {len(MAIN_PATHS)} main pages and sitemap_pages.xml")


if __name__ == "__main__":
    main()
