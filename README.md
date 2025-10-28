**Chrome/Chromium Search Engine Export/Import**

This script solves a problem I have had for a long time, which is how do you export and import Chrome custom search engines? The most significant use case for this is copying search engines over to new browser profiles.

There is unfortunately no built-in method to do this. But some research revealed that there is a database in the Chrome settings folders which contains this information.

By closing Chrome completely and opening this SQLite database via Python, it becomes possible to dump and overwrite the search engines via an external JSON file.

Please buy me lots of coffees (link on my profile page) if you found this useful! I had been struggling to solve this for a long time myself too.
