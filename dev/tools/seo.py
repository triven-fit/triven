# Search text for the two tools pages: title, description, structured data and the "About this tool" section under each tool.
SEO={
'overlay':dict(
 title='Free GPX overlay video maker · Triven',
 h1='Overlay studio',
 desc='Free GPX overlay maker: turn a GPX, TCX or FIT file from Garmin, Coros or Apple Watch into a stats overlay video with pace, heart rate, map and elevation.',
 name='Triven Overlay studio',
 features=['Reads GPX, TCX and FIT files','Pace, speed, distance, heart rate, power, cadence, elevation and time panels','Route map and elevation profile','Drag-and-drop layout with fonts, colours and a logo','Transparent WebM or MP4 export','Speed-up for time-lapse footage'],
 about='''<h2>A free GPX overlay video maker</h2>
<p>Overlay studio turns the data from your run, ride or swim into a video of live stats you can lay over your own footage, like the telemetry overlays on action-camera and race videos. Open a GPX, TCX or FIT file from a Garmin, Coros, Wahoo, Suunto or Apple Watch (or one exported from Strava or intervals.icu), choose what to show, and export.</p>
<h3>What you can show</h3>
<ul><li>Pace, speed, distance, elapsed time and clock time</li><li>Heart rate (with zones), power, cadence and elevation, when your file has them</li><li>A route map with your position moving along it, and an elevation profile</li></ul>
<p>Drag each panel around the preview and resize it, pick fonts and colours, add your logo, and choose landscape, portrait (for Instagram Reels and TikTok) or square. Trim to the part you filmed, and speed it up to match time-lapse or hyperlapse footage.</p>
<h3>How to use it</h3>
<ol><li>Click <b>Open GPX, TCX or FIT</b>, or try the sample run.</li><li>Set the start and end to match your footage.</li><li>Export a transparent WebM, or an MP4 on a solid colour you can key out, and put it on the track above your video in your editor (CapCut, Premiere, DaVinci Resolve, Final Cut or iMovie).</li></ol>
<h3>Questions</h3>
<p><b>Is it free?</b> Yes, with no account, watermark or sign-up.</p>
<p><b>Is my file uploaded?</b> No. Everything runs in your browser, so your route never leaves your device.</p>
<p><b>Where do I get a GPX file?</b> In Garmin Connect, open the activity, click the gear icon and choose Export to GPX (or Export Original for FIT). Strava, Coros and intervals.icu all have an export option on the activity page.</p>
<p><b>I already log my training in Triven.</b> Use <b>Share to Instagram</b> on any activity to put a map or flyby straight over a video, without exporting anything. <a href="/">Triven</a> is a free training log for swimming, cycling, running and multisport.</p>''',
 faq=[('Is the GPX overlay maker free?','Yes. It is free with no account, watermark or sign-up.'),('Is my activity file uploaded?','No. Everything runs in your browser, so your route never leaves your device.'),('Which files does it read?','GPX, TCX and FIT files from Garmin, Coros, Wahoo, Suunto, Apple Watch, Strava and intervals.icu.')]),
'editor':dict(
 title='GPX, TCX &amp; FIT file editor: crop, join, split · Triven',
 h1='Activity file editor',
 desc='Free GPX editor: crop, merge and split GPX, TCX and FIT files from Garmin, Coros or Apple Watch, then save as GPX, TCX or FIT. Nothing is uploaded.',
 name='Triven Activity file editor',
 features=['Crop the start and end of an activity','Join (merge) several activities into one','Split an activity at any point','Keep or remove the gaps between files','Save as GPX, TCX or FIT','Keeps heart rate, cadence, power and elevation'],
 about='''<h2>Crop, join and split activity files</h2>
<p>The activity file editor fixes the everyday problems with exercise files from a Garmin, Coros, Wahoo, Suunto or Apple Watch: a run you forgot to stop, a ride split in two by a café stop or a flat battery, or a race and its warm-up recorded as one activity.</p>
<ul><li><b>Crop:</b> drag the handles to cut off the start or end, such as the drive home you forgot to stop recording.</li>
<li><b>Join (merge):</b> add several files to make one activity, keeping the real break between them or closing it up.</li>
<li><b>Split:</b> click the graph to cut an activity into parts, for example the warm-up, the race and the cool-down.</li>
<li><b>Convert:</b> save the result as GPX, TCX or FIT, with heart rate, cadence, power and elevation kept.</li></ul>
<h3>How to use it</h3>
<ol><li>Click <b>Add files</b> and choose one or more GPX, TCX or FIT files, or try the two sample rides.</li><li>Crop, reorder or split them, and check the result on the map.</li><li>Choose a format and click <b>Save</b>. Several parts download together as a zip.</li></ol>
<p>Then upload the new file to Garmin Connect, Strava, intervals.icu or <a href="/">Triven</a>, and delete the original there so it isn't counted twice.</p>
<h3>Questions</h3>
<p><b>Is it free?</b> Yes, with no account or sign-up.</p>
<p><b>Is my file uploaded?</b> No. Everything runs in your browser and your files never leave your device.</p>
<p><b>Can it merge a FIT file with a GPX file?</b> Yes. Mix any of the three formats and save in whichever you need.</p>''',
 faq=[('Is the GPX editor free?','Yes. It is free with no account or sign-up.'),('Are my files uploaded?','No. Everything runs in your browser and your files never leave your device.'),('Can it merge a FIT file with a GPX file?','Yes. Mix GPX, TCX and FIT files and save the result in whichever format you need.')]),
}
CSS='''.about{border:0!important;max-width:860px;margin:0 auto;padding:36px 20px 56px;font-size:16px;line-height:1.65}
.about h2{font-size:24px;margin:0 0 10px}.about h3{font-size:18px;margin:26px 0 6px}.about ul,.about ol{padding-left:22px}.about li{margin:4px 0}.about a{color:inherit}
.tvf{border-top:1px solid var(--line);padding:16px 20px;font-size:13px;color:var(--mut);display:flex;gap:16px;flex-wrap:wrap;justify-content:center}.tvf a{color:inherit}'''
