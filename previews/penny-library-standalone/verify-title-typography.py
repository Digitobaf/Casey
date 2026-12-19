"""Regression for keyboard apostrophes versus the catalog's typographic quotes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,shutil
root=Path(__file__).resolve().parent;errors=[]
def ready(pg):
 pg.wait_for_selector('.library[data-ready="true"]')
 if pg.evaluate('PennyLibrary.getState().stage!=="waiting"'):pg.wait_for_function('()=>document.querySelector("#slip-popup").open')
def request(pg,title):
 s=pg.evaluate('PennyLibrary.getState()');s.update(index=0,results=[],completed=False,stage='title',checks={'title':False,'card':False},draft={'title':'','card':'','decision':'','renewName':''},sound=False,dailyRenewal={'done':True,'card':'','requestIndex':-1})
 s['deck'][0].update(title=title,kind='ordinary',correctTitle='',card='001427')
 pg.evaluate('(s)=>{localStorage.setItem(PENNY_LIBRARY_CONFIG.storageKey,JSON.stringify(s));localStorage.setItem("unrelated-program","retained");}',s);pg.reload();ready(pg)
def submit(pg,title):pg.locator('#title-input').fill(title);pg.locator('#title-input').press('Enter')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox']);ctx=b.new_context(viewport={'width':900,'height':1100},reduced_motion='reduce');pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));pg.goto('http://127.0.0.1:3000/The-Penny-Library.html?v=6');ready(pg)
 request(pg,'King Solomon’s Mines');pg.locator('#title-input').press_sequentially("King Solomon's Mines");pg.locator('#title-input').press('Enter')
 assert pg.locator('#decision-input').is_enabled() and pg.evaluate('PennyLibrary.getState().checks.title')
 assert pg.evaluate('PennyLibrary.lookupBook("King Solomon\\\'s Mines")')=='CHECKED OUT'
 pg.reload();ready(pg);assert pg.locator('#title-input').input_value()=="King Solomon's Mines" and pg.evaluate('PennyLibrary.getState().deck[0].title')=='King Solomon’s Mines'
 pg.locator('#decision-input').fill('DENIED');pg.locator('#decision-input').press('Enter');pg.wait_for_function('()=>PennyLibrary.getState().stage==="waiting"');assert pg.evaluate('PennyLibrary.getState().results[0].correct') and pg.evaluate('PennyLibrary.totals().pennies')==0
 request(pg,"King Solomon's Mines");submit(pg,'King Solomon’s Mines');assert pg.locator('#decision-input').is_enabled()
 request(pg,'King Solomon’s Mines');submit(pg,'King Solomon‘s Mines');assert pg.locator('#decision-input').is_enabled()
 for wrong in ['King Solomons Mines',"King Solmon's Mines","king Solomon's Mines"]:
  request(pg,'King Solomon’s Mines');submit(pg,wrong);assert not pg.evaluate('PennyLibrary.getState().checks.title') and pg.locator('#title-result').get_attribute('class')=='result error'
 request(pg,"Gulliver's Travels");submit(pg,'Gulliver’s Travels');assert pg.evaluate('PennyLibrary.lookupBook("Gulliver\\\'s Travels")')=='CHECKED OUT' and pg.locator('#card-form').is_hidden() and pg.locator('#decision-input').is_enabled()
 request(pg,'King Solmon’s Mines');submit(pg,"King Solmon's Mines");assert pg.locator('#title-result').inner_text()=='NOT IN CATALOG' and pg.locator('#card-form').is_hidden()
 request(pg,'The “Uncatalogued” Book');submit(pg,'The "Uncatalogued" Book');assert pg.evaluate('PennyLibrary.getState().checks.title') and pg.locator('#title-result').inner_text()=='NOT IN CATALOG'
 for typed in ['Therese Raquin','Thérése Raquin','Thérèse Raquin','The\u0301re\u0300se Raquin']:
  request(pg,'Thérèse Raquin');submit(pg,typed);assert pg.locator('#card-input').is_enabled() and pg.evaluate('PennyLibrary.getState().checks.title')
 request(pg,'Thérèse Raquin');submit(pg,'Therese Raquim');assert not pg.evaluate('PennyLibrary.getState().checks.title')
 assert pg.evaluate('PennyLibrary.lookupBook("Therese Raquin")')=='AVAILABLE'
 assert pg.evaluate('localStorage.getItem("unrelated-program")')=='retained' and not errors,errors
 ctx.close();b.close()
report={'keyboardApostropheRecognizesKingSolomonsMines':True,'plainKeyboardThereseRaquinAccepted':True,'acuteGraveAndDecomposedAccentsAccepted':True,'wrongLettersStillRejectedWithAccentFolding':True,'straightAndCurlyAcceptedInBothDirections':True,'checkedOutClassificationPreservedAcrossQuoteStyles':True,'straightAndCurlyDoubleQuotesAccepted':True,'missingApostropheWrongSpellingAndWrongCaseStillRejected':True,'actualMisspelledRequestRemainsNotInCatalog':True,'draftAndPrintedTitlePreservedAcrossReload':True,'recognizedCheckedOutTitleCanBeCorrectlyDenied':True,'unrelatedStorageRetained':True,'pageErrors':errors}
(root/'review/title-typography.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
