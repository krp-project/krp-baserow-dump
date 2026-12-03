import json
import os
import re
import shutil

from lxml import etree

OUTPUT_DIR = os.path.join("indices")
INPUT_DIR = os.path.join("json_dumps")
TEI_NS = "http://www.tei-c.org/ns/1.0"
XML_NS = "http://www.w3.org/XML/1998/namespace"
WIKIDATA_QID = re.compile(r"\bQ\d+\b")


def build_root(list_title):

    nsmap = {None: TEI_NS}

    root = etree.Element(f"{{{TEI_NS}}}TEI", nsmap=nsmap)
    root.set(f"{{{XML_NS}}}lang", "de")

    tei_header = etree.SubElement(root, f"{{{TEI_NS}}}teiHeader")

    tei_filedesc = etree.SubElement(tei_header, f"{{{TEI_NS}}}fileDesc")

    tei_titlestmt = etree.SubElement(tei_filedesc, f"{{{TEI_NS}}}titleStmt")

    tei_title = etree.SubElement(tei_titlestmt, f"{{{TEI_NS}}}title")
    tei_title.text = list_title

    tei_pubstmt = etree.SubElement(tei_filedesc, f"{{{TEI_NS}}}publicationStmt")

    tei_publisher = etree.SubElement(tei_pubstmt, f"{{{TEI_NS}}}publisher", key="https://d-nb.info/gnd/1001454-8")
    tei_publisher.text = "Österreichische Akademie der Wissenschaften"

    tei_sourcedesc = etree.SubElement(tei_filedesc, f"{{{TEI_NS}}}sourceDesc")

    tei_sourcedesc_p = etree.SubElement(tei_sourcedesc, f"{{{TEI_NS}}}p")
    tei_sourcedesc_p.text = "Converted from Baserow data " \
        "dumped as JSON to https://github.com/krp-project/krp-baserow-dump"

    return root


shutil.rmtree(OUTPUT_DIR, ignore_errors=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# listPerson

input_path = os.path.join(INPUT_DIR, "persons.json")

with open(input_path, "r", encoding="utf-8") as json_file:
    data = json.load(json_file)

persons = data.values()

root = build_root("Personenregister zum Projekt „Die Protokolle des österreichischen Kabinettsrates 1919–1920“")

tei_text = etree.SubElement(root, f"{{{TEI_NS}}}text")

tei_body = etree.SubElement(tei_text, f"{{{TEI_NS}}}body")

tei_listperson = etree.SubElement(tei_body, f"{{{TEI_NS}}}listPerson")

for person in persons:

    tei_person = etree.SubElement(tei_listperson, f"{{{TEI_NS}}}person",
                                  attrib={f"{{{XML_NS}}}id": person["krp_person_id"]})

    tei_persname = etree.SubElement(tei_person, f"{{{TEI_NS}}}persName")
    tei_persname.text = person["label"]

    if person["date_of_birth"] or person["place_of_birth"] or person["Geburtsort"]:
        tei_birth = etree.SubElement(tei_person, f"{{{TEI_NS}}}birth")

        if person["date_of_birth"]:
            tei_birth_date = etree.SubElement(tei_birth, f"{{{TEI_NS}}}date")
            tei_birth_date.set("when-iso", person["date_of_birth"])
            tei_birth_date.text = person["date_of_birth"]

        if person["place_of_birth"] or person["Geburtsort"]:
            tei_birth_place = etree.SubElement(tei_birth, f"{{{TEI_NS}}}placeName")
            if person["place_of_birth"]:
                tei_birth_place.set("ref", f"#krp_place_id__{person["place_of_birth"][0]["id"]}")
                tei_birth_place.text = person["place_of_birth"][0]["value"]
            elif person["Geburtsort"]:
                tei_birth_place.text = person["Geburtsort"]

    if person["date_of_death"] or person["place_of_death"] or person["Sterbeort"]:
        tei_death = etree.SubElement(tei_person, f"{{{TEI_NS}}}death")

        if person["date_of_death"]:
            tei_death_date = etree.SubElement(tei_death, f"{{{TEI_NS}}}date")
            tei_death_date.set("when-iso", person["date_of_death"])
            tei_death_date.text = person["date_of_death"]

        if person["place_of_death"] or person["Sterbeort"]:
            tei_death_place = etree.SubElement(tei_death, f"{{{TEI_NS}}}placeName")
            if person["place_of_death"]:
                tei_death_place.set("ref", f"#krp_place_id__{person["place_of_death"][0]["id"]}")
                tei_death_place.text = person["place_of_death"][0]["value"]
            elif person["Sterbeort"]:
                tei_death_place.text = person["Sterbeort"]

    if person["occupation"]:
        tei_occupation = etree.SubElement(tei_person, f"{{{TEI_NS}}}occupation")
        tei_occupation.text = person["occupation"]

    if person["gnd_url"]:
        tei_person_idno_gnd = etree.SubElement(tei_person, f"{{{TEI_NS}}}idno", type="URL", subtype="GND")
        tei_person_idno_gnd.text = person["gnd_url"]

    if person["wikidata_url"]:
        wikidata_qid = WIKIDATA_QID.search(person["wikidata_url"])
        if wikidata_qid:
            tei_person_idno_wd = etree.SubElement(tei_person, f"{{{TEI_NS}}}idno", type="URL", subtype="WIKIDATA")
            tei_person_idno_wd.text = f"http://www.wikidata.org/entity/{wikidata_qid.group()}"

    if person["mpr_person_id"] and person["mpr_person_id"] != "0":
        tei_person_idno_mpr = etree.SubElement(tei_person, f"{{{TEI_NS}}}idno", type="URL", subtype="MPR")
        tei_person_idno_mpr.text = f"https://mpr.acdh.oeaw.ac.at/entity/{person["mpr_person_id"]}/"

output_path = os.path.join(OUTPUT_DIR, "listperson.xml")

pi = etree.ProcessingInstruction("xml-model",
                                 "href='http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng' " \
                                 "type='application/xml' schematypens='http://relaxng.org/ns/structure/1.0'")
root.addprevious(pi)

tree = etree.ElementTree(root)

tree.write(output_path, encoding="utf-8", xml_declaration=True, pretty_print=True)

# listPlace

input_path = os.path.join(INPUT_DIR, "places.json")

with open(input_path, "r", encoding="utf-8") as json_file:
    data = json.load(json_file)

places = data.values()

root = build_root("Ortsregister zum Projekt „Die Protokolle des österreichischen Kabinettsrates 1919–1920“")

tei_text = etree.SubElement(root, f"{{{TEI_NS}}}text")

tei_body = etree.SubElement(tei_text, f"{{{TEI_NS}}}body")

tei_listplace = etree.SubElement(tei_body, f"{{{TEI_NS}}}listPlace")

for place in places:

    tei_place = etree.SubElement(tei_listplace, f"{{{TEI_NS}}}place",
                                 attrib={f"{{{XML_NS}}}id": place["krp_place_id"]})

    tei_placename = etree.SubElement(tei_place, f"{{{TEI_NS}}}placeName")
    tei_placename.text = place["label"]

    if place["alternative_name"]:
        tei_placename_alt = etree.SubElement(tei_place, f"{{{TEI_NS}}}placeName", type="alt")
        tei_placename_alt.text = place["alternative_name"]

    if place["latitude"] and place["longitude"]:
        tei_location = etree.SubElement(tei_place, f"{{{TEI_NS}}}location")
        tei_geo = etree.SubElement(tei_location, f"{{{TEI_NS}}}geo")
        tei_geo.text = f"{place["latitude"]} {place["longitude"]}"

    if place["geonames_url"]:
        geonames_id = re.search(r"\b\d+\b", place["geonames_url"])
        if geonames_id:
            tei_place_idno_gn = etree.SubElement(tei_place, f"{{{TEI_NS}}}idno", type="URL", subtype="GEONAMES")
            tei_place_idno_gn.text = f"https://sws.geonames.org/{geonames_id.group()}/"

    if place["wikidata_url"]:
        wikidata_qid = WIKIDATA_QID.search(place["wikidata_url"])
        if wikidata_qid:
            tei_place_idno_wd = etree.SubElement(tei_place, f"{{{TEI_NS}}}idno", type="URL", subtype="WIKIDATA")
            tei_place_idno_wd.text = f"http://www.wikidata.org/entity/{wikidata_qid.group()}"

    if place["gnd_url"]:
        tei_place_idno_gnd = etree.SubElement(tei_place, f"{{{TEI_NS}}}idno", type="URL", subtype="GND")
        tei_place_idno_gnd.text = place["gnd_url"]

    if place["mpr_place_id"] and place["mpr_place_id"] != "0":
        tei_place_idno_mpr = etree.SubElement(tei_place, f"{{{TEI_NS}}}idno", type="URL", subtype="MPR")
        tei_place_idno_mpr.text = f"https://mpr.acdh.oeaw.ac.at/entity/{place["mpr_place_id"]}/"

output_path = os.path.join(OUTPUT_DIR, "listplace.xml")

pi = etree.ProcessingInstruction("xml-model",
                                 "href='http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng' " \
                                 "type='application/xml' schematypens='http://relaxng.org/ns/structure/1.0'")
root.addprevious(pi)

tree = etree.ElementTree(root)

tree.write(output_path, encoding="utf-8", xml_declaration=True, pretty_print=True)

# listOrg

input_path = os.path.join(INPUT_DIR, "organizations.json")

with open(input_path, "r", encoding="utf-8") as json_file:
    data = json.load(json_file)

organizations = data.values()

root = build_root("Organisationenregister zum Projekt „Die Protokolle des österreichischen Kabinettsrates 1919–1920“")

tei_text = etree.SubElement(root, f"{{{TEI_NS}}}text")

tei_body = etree.SubElement(tei_text, f"{{{TEI_NS}}}body")

tei_listorg = etree.SubElement(tei_body, f"{{{TEI_NS}}}listOrg")

for organization in organizations:

    tei_org = etree.SubElement(tei_listorg, f"{{{TEI_NS}}}org",
                               attrib={f"{{{XML_NS}}}id": organization["krp_org_id"]})

    tei_orgname = etree.SubElement(tei_org, f"{{{TEI_NS}}}orgName")
    tei_orgname.text = organization["label"]

    if organization["gnd_url"]:
        tei_org_idno_gnd = etree.SubElement(tei_org, f"{{{TEI_NS}}}idno", type="URL", subtype="GND")
        tei_org_idno_gnd.text = organization["gnd_url"]

    if organization["wikidata_url"]:
        wikidata_qid = WIKIDATA_QID.search(organization["wikidata_url"])
        if wikidata_qid:
            tei_org_idno_wd = etree.SubElement(tei_org, f"{{{TEI_NS}}}idno", type="URL", subtype="WIKIDATA")
            tei_org_idno_wd.text = f"http://www.wikidata.org/entity/{wikidata_qid.group()}"

    if organization["mpr_org_id"] and organization["mpr_org_id"] != "0":
        tei_org_idno_mpr = etree.SubElement(tei_org, f"{{{TEI_NS}}}idno", type="URL", subtype="MPR")
        tei_org_idno_mpr.text = f"https://mpr.acdh.oeaw.ac.at/entity/{organization["mpr_org_id"]}/"

output_path = os.path.join(OUTPUT_DIR, "listorg.xml")

pi = etree.ProcessingInstruction("xml-model",
                                 "href='http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng' " \
                                 "type='application/xml' schematypens='http://relaxng.org/ns/structure/1.0'")
root.addprevious(pi)

tree = etree.ElementTree(root)

tree.write(output_path, encoding="utf-8", xml_declaration=True, pretty_print=True)

# listEvent

input_path = os.path.join(INPUT_DIR, "events.json")

with open(input_path, "r", encoding="utf-8") as json_file:
    data = json.load(json_file)

events = data.values()

root = build_root("Ereignisregister zum Projekt „Die Protokolle des österreichischen Kabinettsrates 1919–1920“")

tei_text = etree.SubElement(root, f"{{{TEI_NS}}}text")

tei_body = etree.SubElement(tei_text, f"{{{TEI_NS}}}body")

tei_listevent = etree.SubElement(tei_body, f"{{{TEI_NS}}}listEvent")

for event in events:

    tei_event = etree.SubElement(tei_listevent, f"{{{TEI_NS}}}event",
                                 attrib={f"{{{XML_NS}}}id": event["krp_event_id"]})
    if event["start_date"]:
        tei_event.set("notBefore-iso", event["start_date"])
    if event["end_date"]:
        tei_event.set("notAfter-iso", event["end_date"])

    tei_eventname = etree.SubElement(tei_event, f"{{{TEI_NS}}}eventName")
    tei_eventname.text = event["label"]

    if event["gnd_url"]:
        tei_event_idno_gnd = etree.SubElement(tei_event, f"{{{TEI_NS}}}idno", type="URL", subtype="GND")
        tei_event_idno_gnd.text = event["gnd_url"]

    if event["wikidata_url"]:
        wikidata_qid = WIKIDATA_QID.search(event["wikidata_url"])
        if wikidata_qid:
            tei_event_idno_wd = etree.SubElement(tei_event, f"{{{TEI_NS}}}idno", type="URL", subtype="WIKIDATA")
            tei_event_idno_wd.text = f"http://www.wikidata.org/entity/{wikidata_qid.group()}"

    if event["mpr_event_id"] and event["mpr_event_id"] != "0":
        tei_event_idno_mpr = etree.SubElement(tei_event, f"{{{TEI_NS}}}idno", type="URL", subtype="MPR")
        tei_event_idno_mpr.text = f"https://mpr.acdh.oeaw.ac.at/entity/{event["mpr_event_id"]}/"

    if event["other_url"] and event["other_url"] != "0":
        tei_event.set("ref", event["other_url"])

output_path = os.path.join(OUTPUT_DIR, "listevent.xml")

pi = etree.ProcessingInstruction("xml-model",
                                 "href='http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng' " \
                                 "type='application/xml' schematypens='http://relaxng.org/ns/structure/1.0'")
root.addprevious(pi)

tree = etree.ElementTree(root)

tree.write(output_path, encoding="utf-8", xml_declaration=True, pretty_print=True)

# listBibl

input_path = os.path.join(INPUT_DIR, "works.json")

with open(input_path, "r", encoding="utf-8") as json_file:
    data = json.load(json_file)

works = data.values()

root = build_root("Werksregister zum Projekt „Die Protokolle des österreichischen Kabinettsrates 1919–1920“")

tei_text = etree.SubElement(root, f"{{{TEI_NS}}}text")

tei_body = etree.SubElement(tei_text, f"{{{TEI_NS}}}body")

tei_listbibl = etree.SubElement(tei_body, f"{{{TEI_NS}}}listBibl")

for work in works:

    tei_bibl = etree.SubElement(tei_listbibl, f"{{{TEI_NS}}}bibl",
                                attrib={f"{{{XML_NS}}}id": work["krp_work_id"]})

    if work["author"]:
        for author in work["author"]:
            tei_author = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}author")
            tei_author.set("ref", f"#krp_person_id__{author["id"]}")
            tei_author.set("n", str(work["author"].index(author) + 1))

            tei_author_persname = etree.SubElement(tei_author, f"{{{TEI_NS}}}persName")

            m = re.match(r"^([\w\s\(\)\[\]-]+),\s([\w-]+).*$", author["value"])

            if m:
                if m.group(2) not in ["Dr", "Ing", "Mag", "Prof"]:
                    tei_author_forename = etree.SubElement(tei_author_persname, f"{{{TEI_NS}}}forename")
                    tei_author_forename.text = m.group(2)

                tei_author_surname = etree.SubElement(tei_author_persname, f"{{{TEI_NS}}}surname")
                tei_author_surname.text = m.group(1)

            else:
                tei_author_persname.text = author["value"]

    tei_title = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}title")
    tei_title.text = work["label"]

    if work["item_type"]:
        tei_bibl.set("type", work["item_type"]["value"])

        if work["item_type"]["value"] == "book" or work["item_type"]["value"] == "doctoral_thesis":
            tei_title.set("level", "m")
        elif work["item_type"]["value"] == "article_in_collection" or work["item_type"]["value"] == "article_in_journal" or work["item_type"]["value"] == "encyclopedia_entry":
            tei_title.set("level", "a")

    if work["editor"]:
        for editor in work["editor"]:
            tei_editor = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}editor")
            tei_editor.set("ref", f"#krp_person_id__{editor["id"]}")
            tei_editor.set("n", str(work["editor"].index(editor) + 1))

            tei_editor_persname = etree.SubElement(tei_editor, f"{{{TEI_NS}}}persName")

            m = re.match(r"^([\w\s\(\)\[\]-]+),\s([\w-]+).*$", editor["value"])

            if m:
                if m.group(2) not in ["Dr", "Ing", "Mag", "Prof"]:
                    tei_editor_forename = etree.SubElement(tei_editor_persname, f"{{{TEI_NS}}}forename")
                    tei_editor_forename.text = m.group(2)

                tei_editor_surname = etree.SubElement(tei_editor_persname, f"{{{TEI_NS}}}surname")
                tei_editor_surname.text = m.group(1)

            else:
                tei_editor_persname.text = editor["value"]

    if work["publication_title"]:
        tei_title_higher = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}title")
        tei_title_higher.text = work["publication_title"]

        if work["item_type"]["value"] == "article_in_journal":
            tei_title_higher.set("level", "j")
        else:
            tei_title_higher.set("level", "m")

    if work["series"]:
        tei_title_series = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}title", level="s")
        tei_title_series.text = work["series"]

    if work["series_number"]:
        tei_series_no = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}biblScope", unit="volume")
        tei_series_no.text = work["series_number"]

    if work["publisher"]:
        for publisher in work["publisher"]:
            tei_publisher = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}publisher")
            tei_publisher.set("ref", f"#krp_org_id__{publisher["id"]}")
            tei_publisher.text = publisher["value"]

    if work["date"]:
        tei_bibl_published = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}date", type="published")

        if re.match(r"^\d{4}$", work["date"]) or re.match(r"^\d{4}-\d{2}$", work["date"]) or re.match(r"^\d{4}-\d{2}-\d{2}$", work["date"]):
            tei_bibl_published.set("when-iso", work["date"])
        else:
            tei_bibl_published.text = work["date"]

    if work["issn"]:

        m = re.match(r"^(\d{4})(\d{4})$", work["issn"])
        if m:
            tei_bibl_issn = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}idno", type="ISSN")
            tei_bibl_issn.text = f"{m.group(1)}-{m.group(2)}"

    if work["isbn"]:
        tei_bibl_isbn = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}idno", type="ISBN")
        tei_bibl_isbn.text = work["isbn"]

    if work["volume"]:
        tei_volume = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}biblScope", unit="volume")
        tei_volume.text = work["volume"]

    if work["issue"]:
        tei_issue = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}biblScope", unit="issue")
        tei_issue.text = work["issue"]

    if work["pages"]:
        tei_page = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}biblScope", unit="page")
        tei_page.text = work["pages"]

        m = re.match(r"^(\d+)-(\d+)$", work["pages"])
        m_single = re.match(r"^(\d+)$", work["pages"])
        if m:
            tei_page.set("from", m.group(1))
            tei_page.set("to", m.group(2))
        if m_single:
            tei_page.set("from", m_single.group(1))
            tei_page.set("to", m_single.group(1))

    if work["doi"]:
        tei_bibl_idno_doi = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}idno", type="URL", subtype="DOI")
        tei_bibl_idno_doi.text = work["doi"]

    if work["url"]:
        tei_bibl_ref = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}ref", target=work["url"])

    if (work["url"] or work["doi"]) and work["accessed"]:
        tei_bibl_accessed = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}date", type="accessed")
        tei_bibl_accessed.set("when-iso", work["accessed"])

    if work["mpr_work_id"] and work["mpr_work_id"] != "0":
        tei_bibl_idno_mpr = etree.SubElement(tei_bibl, f"{{{TEI_NS}}}idno", type="URL", subtype="MPR")
        tei_bibl_idno_mpr.text = f"https://mpr.acdh.oeaw.ac.at/entity/{work["mpr_work_id"]}/"    

output_path = os.path.join(OUTPUT_DIR, "listbibl.xml")

pi = etree.ProcessingInstruction("xml-model",
                                 "href='http://www.tei-c.org/release/xml/tei/custom/schema/relaxng/tei_all.rng' " \
                                 "type='application/xml' schematypens='http://relaxng.org/ns/structure/1.0'")
root.addprevious(pi)

tree = etree.ElementTree(root)

tree.write(output_path, encoding="utf-8", xml_declaration=True, pretty_print=True)
