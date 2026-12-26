SEN'S PRO PWA

Files:
- index.html: app interface
- style.css: responsive styling
- app.js: spreadsheet operations
- manifest.json: install and share-target metadata
- service-worker.js: offline cache and incoming .senpro share handler
- icon.svg: app icon

Run/deploy:
1. Upload the contents of this folder (not the folder itself) to the root of a GitHub Pages site.
2. Open the HTTPS Pages URL in Chrome on Android.
3. Use the browser menu > Install app / Add to Home screen.

Data:
- The app does not upload spreadsheet data to a server.
- Save downloads a .senpro file to the device.
- Open imports .senpro through the browser file picker.
- Share uses the Android/browser share sheet when supported, otherwise downloads the file.
- Receiving .senpro from Android share sheet requires Web Share Target support in the installed browser/PWA. File picker is the fallback.

Grid:
- Starts with 100 rows and 26 columns.
- The grid grows by 100 rows when scrolling downward and by 10 columns when scrolling right; there is no fixed 30x10 cap.
- Rows/columns can also be extended with toolbar buttons.


IMPORT SUPPORT (OPEN ONLY)
- Native Sen's Pro: .senpro
- Excel: .xlsx and .xls (first worksheet is imported)
- OpenDocument Spreadsheet: .ods (first worksheet is imported)
- Delimited text: .csv, .tsv, .txt
- Tables: .html and .htm
- Structured tables: .json
- XML workbook data: .xml when recognized by the spreadsheet reader
Imported files are converted into editable cell values in Sen's Pro. Original files are not modified. Use Save to keep an editable .senpro copy. Importing Excel/ODS formats uses the SheetJS browser library; connect to the internet once so the library can load and be cached for later offline use. Complex formatting, charts, macros, formulas as formulas, and multiple worksheets are not preserved by this basic importer; the first worksheet's displayed cell values are imported.

Branding: The Sen's Pro generated icon is integrated as the home-screen icon, browser icon, top-bar logo, and home-screen artwork.
