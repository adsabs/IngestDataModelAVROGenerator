import json
import re
from datetime import datetime
def unpack_json(partial_json):
    for key in partial_json.keys():
        try:
            partial_json[key] = json.loads(partial_json[key])
        except ValueError:
            continue

#This is only for testing
with open("master_test.json", "r") as f:
    master_record = json.load(f)

unpack_json(master_record)

nonbib_data = master_record.get("nonbib_data")
properties = nonbib_data.get("properties")

#RecordData
RecordData = {}
RecordData["createdTime"] = master_record["created"]
RecordData["parsedTime"] = datetime.now().strftime("%Y-%m-%d, %H:%M:%S.%f")
#The ingest_data_model needs to be updated to include these new options
RecordData["loadType"] = "fromMaster"
RecordData["loadFormat"] = "JSON"
RecordData["loadLocation"] = "postgres"
RecordData["recordOrigin"] = "MasterDB"

#relatedTo
relatedTo = []
if master_record.get("ASSOCIATED"):
    for relation, relationship in master_record["ASSOCIATED"].items():
        relatedto = {}
        relatedto["relationship"] = "related"
        #This is currently going to be a bibcode will that be an issue?
        relatedto["relatedDocID"] = relation
        relatedTo.append(relatedto)

#editorialHistory
EdHist = {}
receivedDates = []
revisedDates = []
acceptedDate = []

#pubDate
PubDates = {}
PubDates["electrDate"] = ""
PubDates["printDate"] = ""
PubDates["otherDate"] = []

#Publication
Publication = {}
Publication["docType"] = master_record["bib_data"].get("doctype")
Publication["pubName"] = master_record["bib_data"].get("pub")
Publication["issueNum"] = master_record["bib_data"].get("issue")
Publication["volumeNum"] = master_record["bib_data"].get("volume")
Publication["pubYear"] = master_record["bib_data"].get("year")
Publication["isRefereed"] = master_record["metrics"].get("refereed", False)

#persistentIDs -> identifiers
#Do we want to drop bibcodes from persistentIDs?
persistentIDs = []
doi_string = re.compile("^10\\.\\d+(\\.\\d+)?/\\S+$")
for id in master_record["bib_data"].get("identifier"):
    if re.match(doi_string, id):
        persistentIDs.append({"DOI": id})
    elif id.startswith("ISBN"):
        #This is currently incomplete and will fail validation
        persistentIDs.append({"ISBN": id})
publisherIDs = []
publisherID = {"attribute": "ADSBibcode", "Identifier": master_record.get("bibcode")}

#For preprints, I am assuming we have a list of preprint servers and have a way of matching their identifiers?

pagination = {}
pagination["firstPage"] = master_record["bib_data"].get("page")[0]
pagination["lastPage"] = master_record["bib_data"].get("page_range").split("-")[-1]
pagination["pageCount"] = master_record["bib_data"].get("page_count")
pagination["pageRange"] = master_record["bib_data"].get("page_range")
pagination["electronicID"] = master_record["bib_data"].get("electronicID")

authors = []
author_names = master_record["augments"].get("author", [])
for i in range(0, len(author_names)):
    author_dict = {}
    author_dict["name"] = author_names[i]
    author_dict["affiliation"] = []
    Affil = {}
    Affil["affPubRaw"] = master_record["augments"].get("aff_raw")[i]
    Affil["affPubID"] = master_record["augments"].get("aff_id")[i]
    #not sure what this one is.
    Affil["affPubIDType"] = master_record["augments"].get("aff_type")
    author_dict["affiliation"].append(Affil)
    authors.append(author_dict)
#attributes -> need to better understand this section

#esources -> note ADS_SCAN and ADS_PDF are also esource types not currently in the enum
esources = []
for data_link in nonbib_data.get("data_link_rows"):
    source = {}
    if data_link["link_type"] == "ESOURCE":
        source["source"] = data_link["link_sub_type"].lower()
        source["location"] = data_link["url"]
        esources.append(source)

#title
title = {}
title["textEnglish"] = master_record["bib_data"].get("title")

#abstract
abstract = {}
abstract["textEnglish"] = master_record["bib_data"].get("abstract")
final_record = {}

#comments -> Still need to finish this one

#fulltext
fulltext = {}

fulltext["body"] = master_record["fulltext"].get("body")
if fulltext.get("body"):
    fulltext["language"] = master_record["fulltext"].get("language", "English")

final_record["recordData"] = RecordData
final_record["relatedTo"] = relatedTo
final_record["editorialHistory"] = EdHist
final_record["pubDate"] = PubDates
final_record["publication"] = Publication
final_record["persistentIDs"] = persistentIDs
final_record["publisherIDs"] = publisherIDs
final_record["pagination"] = pagination
final_record["authors"] = authors
final_record["title"] = title
final_record["abstract"] = abstract
final_record["fulltext"] = fulltext

print(json.dumps(final_record))