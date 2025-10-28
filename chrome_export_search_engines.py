import os.path
import sqlite3
import re
import json

##This script will export/import Chrome/Chromium search engines on Linux.
##To use: First, close the Chrome/Chromium browser. Then run main() which will call the export function first on the old profile path (outpath), followed by the import browser on the new profile path (inpath).
##If you already have a JSON file of search engines, then comment out the export part of the main() routine.

outpath = '~/.config/BraveSoftware/Brave-Browser/Default/Web Data'
outfile ='search_engines_from_chrome.json'
inpath = '~/.config/BraveSoftware/Brave-Browser/Profile 2/Web Data'
def export(path, outfile):
	path = os.path.expanduser(path)
	conn = sqlite3.connect(path)
	with conn:
		try:
			keywords = conn.execute('''select * from keywords''')
		except sqlite3.OperationalError:
			print("Is Chrome running? Must be closed to work.\n")
			raise
	
	search_engines = [{'name': kw[1], 'keyword': kw[2], 'url': kw[4]} for kw in keywords if re.search(r'{searchTerms}', kw[4])]
	output = json.dumps(search_engines, sort_keys=True, indent=4, separators=(',', ': '))
	with open(outfile, 'w') as w:
		w.write(output)

def myimport(path, outfile):
	search_engines = json.load(open(outfile, 'r'))
	path = os.path.expanduser(path)
	conn = sqlite3.connect(path)
	with conn:
		try:
			keywords = conn.execute('''select * from keywords''')
		except sqlite3.OperationalError:
			print("Is Chrome running? Must be closed to work.\n")
			raise
		
		#column names:
		#[x[0] for x in keywords.description]
		existingkeywords = list(keywords)
		#'id', 'short_name', 'keyword', 'favicon_url', 'url', 'safe_for_autoreplace', 'originating_url', 'date_created', 'usage_count', 'input_encodings', 'suggest_url', 'prepopulate_id', 'created_by_policy', 'last_modified', 'sync_guid', 'alternate_urls', 'image_url', 'search_url_post_params', 'suggest_url_post_params', 'image_url_post_params', 'new_tab_url', 'last_visited', 'created_from_play_api', 'is_active', 'starter_pack_id', 'enforced_by_policy', 'featured_by_policy'
		#format:
		#(169, 'dollartree.com', 'dollartree.com', 'https://www.dollartree.com/file/v8569639453284500459/general/Dollar-Tree-Icon-RGB-SM.png', 'https://www.dollartree.com/searchresults?Ntt={searchTerms}', 0, '', 13247708429627858, 16, 'UTF-8', '', 0, 0, 13262682179800402, '9b08a53c-a024-4d49-b293-dd725b405aa9', '[]', '', '', '', '', '', 13352607019926295, 0, 1, 0, 0, 0)
		##1, 2, 4 are the main indices to the important values that get edited by this: search name, website, and search URL.
		
		##Now write to SQL
		#<>import pdb; pdb.set_trace()
		oldkeywords = {x:'' for x in [y[2] for y in existingkeywords]}
		newkeywords = [x for x in search_engines if x['keyword'] not in oldkeywords]
		keywordtemplate = list(existingkeywords[-1])
		keywordtemplate[3] = '' #favicon
		maxindex = max([x[0] for x in existingkeywords])
		for j in range(len(newkeywords)):
			addit = keywordtemplate.copy()
			addit[0] = maxindex+1
			maxindex += 1
			addit[1] = newkeywords[j]['name']
			addit[2] = newkeywords[j]['keyword']
			addit[4] = newkeywords[j]['url']
			existingkeywords.append(tuple(addit))
			sqlcommand = "insert into keywords(id, short_name, keyword, favicon_url, url, safe_for_autoreplace, originating_url, date_created, usage_count, input_encodings, suggest_url, prepopulate_id, created_by_policy, last_modified, sync_guid, alternate_urls, image_url, search_url_post_params, suggest_url_post_params, image_url_post_params, new_tab_url, last_visited, created_from_play_api, is_active, starter_pack_id, enforced_by_policy, featured_by_policy) VALUES (\"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\", \"{}\")".format(*addit)
			_ = conn.execute(sqlcommand)
			conn.commit()
		
		print("successfully wrote search engines to new profile SQLite")
	
	return

if __name__ == "__main__":
	export(path, outfile)
	myimport(inpath, outfile)
	pass