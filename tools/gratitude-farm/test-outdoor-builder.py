"""Private-input importer and safe upgrade verification for the title/pets update."""
from pathlib import Path
import json,shutil,subprocess,tempfile,zipfile
repo=Path(__file__).resolve().parents[2]
sources=[str(p)for p in Path('/workspace/attachments').glob('*/*.zip') if p.name in ['gfarm_part1_sprites.zip','gfarm_part2_sound_title.zip','gfarm_part3_ui.zip','gfarm_part4_animals.zip']]
sources.append('/workspace/attachments/d9fb4074-889a-4c4a-a568-edc6683b0606/codex_handoff_hm_gratitude.zip')
recordings=[Path('/workspace/attachments/21ad90af-6bb5-42fa-83fe-cecac4acefd9/btn_title_640x480.mp4'),Path('/workspace/attachments/d9537072-d039-4e4b-9653-016aa721f2a6/btn_gameplay_ImItpMcTDFo_640x480.mp4')]
with tempfile.TemporaryDirectory(prefix='outdoor-import-',dir='/tmp')as t:
 root=Path(t)
 with zipfile.ZipFile(repo/'previews/Gratitude-Farm-Outdoor-Mockup-Code.zip')as z:z.extractall(root)
 def run(args,okay=True):
  args={'home':'/nonexistent',**args};code="import {buildOutdoor} from './tools/gratitude-farm/build-outdoor.mjs';console.log(JSON.stringify(buildOutdoor(process.cwd(),"+json.dumps(args)+")));"
  p=subprocess.run(['node','--input-type=module','-e',code],cwd=root,text=True,capture_output=True)
  assert (p.returncode==0)==okay,(p.stdout,p.stderr)
  return json.loads(p.stdout.strip().splitlines()[-1])if okay else p
 output=root/'Gratitude-Farm-Outdoor-Mockup.html'
 run({'sources':[],'search':False},False);assert not output.exists()
 run({'sources':sources,'search':False},False);assert not output.exists()
 for p in recordings:shutil.copy2(p,root/(p.stem+' (1)'+p.suffix))
 result=run({'sources':sources,'search':False});assert result['originalTitlePresent']and result['horsePresent']and result['dogFromRecording']
 compiled=output.read_text();expected=Path('/workspace/gratitude-outdoor-mockup/Gratitude-Farm-Outdoor-Mockup.html').read_text()
 def data(h):return json.loads(h.split('const DATA=',1)[1].split(';</script>',1)[0])
 assert data(compiled)==data(expected)
 assert not run({'sources':sources,'search':False})['changed']
 output.write_text('existing owner file');run({'sources':sources,'search':False},False);assert output.read_text()=='existing owner file'
 previous=Path('/workspace/gratitude-outdoor-mockup/previous-default.html').read_bytes();output.write_bytes(previous)
 upgrade=run({'sources':sources,'search':False});assert upgrade['backup'];backup=Path(upgrade['backup']);assert backup.read_bytes()==previous
 assert not run({'sources':sources,'search':False})['changed']
 backup.write_text('existing owner backup');output.write_bytes(previous);run({'sources':sources,'search':False},False);assert backup.read_text()=='existing owner backup'and output.read_bytes()==previous
 backup.write_bytes(previous);run({'sources':sources,'search':False})
 previous=Path('/workspace/gratitude-outdoor-mockup/previous-e7f70ac.html').read_bytes();output.write_bytes(previous)
 walking=run({'sources':sources,'search':False});assert walking['backup'] and Path(walking['backup']).read_bytes()==previous
 assert not run({'sources':sources,'search':False})['changed']
 clip=root/(recordings[0].stem+' (1).mp4');raw=bytearray(clip.read_bytes());raw[-1]^=1;clip.write_bytes(raw);saved=output.read_bytes();run({'sources':sources,'search':False},False);assert output.read_bytes()==saved
 print(json.dumps({'missingSourcesStopBeforeWrite':True,'requiredRecordingsChecked':True,'numberedVideoNamesSupported':True,'compiledDataMatchesReviewedPreview':True,'identicalRebuildSafe':True,'unknownHTMLPreserved':True,'knownPreviewUpgradeBackedUp':True,'latestDeliveredPreviewUpgradeBackedUp':True,'unknownBackupPreserved':True,'modifiedTitleRejected':True,'privateGameMediaImportedLocally':True}))
