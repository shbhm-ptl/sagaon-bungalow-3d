"""Puts the finished frames together into renders/Sagaon_Bungalow_Plan_A_walkthrough.mp4 and says which frames are missing.
Uses ffmpeg if the computer has it, otherwise Blender's own video export."""
import sys,os,re,glob,shutil,subprocess
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,HERE);import walk
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];arg=lambda k,d:A[A.index('--'+k)+1] if '--'+k in A else d
SRC=os.path.abspath(arg('frames',ROOT+'/renders/video'));OUT=os.path.abspath(arg('out',ROOT+'/renders/Sagaon_Bungalow_Plan_A_walkthrough.mp4'));N=len(walk.frames());a,b=int(arg('from',0)),int(arg('to',N))
miss=[i for i in range(a,b) if not os.path.exists(f'{SRC}/f{i:05d}.jpg')]
if miss:
    print(f'\n>>> {len(miss)} of {b-a} frames are still missing, the first one is {miss[0]}. Copy the other Mac\'s frames over, or run "./run.sh video" to make the rest here.');sys.exit(1)
T=(b-a)/walk.FPS;ff=None if '--blender' in A else shutil.which('ffmpeg') or next((p for p in('/opt/homebrew/bin/ffmpeg','/usr/local/bin/ffmpeg') if os.path.exists(p)),None)
if ff:   # each shot gets a very light clean-up between its own frames; the first stairs shot is lit by one lamp, so it is brightened; fades at the two ends
    F=walk.frames();cuts=[a]+[i for i in range(a+1,b) if F[i]['cut']]+[b];inp=[];g=''
    for k,(x,y) in enumerate(zip(cuts,cuts[1:])):
        inp+=['-framerate',str(walk.FPS),'-start_number',str(x),'-t',f'{(y-x)/walk.FPS:.4f}','-i',SRC+'/f%05d.jpg'];lift="format=gbrp,"+"lutrgb="+":".join(f"{c}='255*(1-pow(max(0,1-val/255),1.7))'" for c in 'rgb')+"," if F[x]['shot']=='Up the stairs' else ''
        g+=f'[{k}:v]{lift}scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv444p,hqdn3d=1:0.8:4:4,setsar=1[s{k}];'
    n=len(cuts)-1;g+=''.join(f'[s{k}]' for k in range(n))+f'concat=n={n}:v=1:a=0,fade=t=in:d=0.6,fade=t=out:st={T-.9:.3f}:d=0.9,format=yuv420p[v]'
    subprocess.run([ff,'-y','-loglevel','error',*inp,'-filter_complex',g,'-map','[v]','-r',str(walk.FPS),'-c:v','libx264','-preset','slow','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',OUT],check=True)
else:
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;r=S.render;im=bpy.data.images.load(f'{SRC}/f{a:05d}.jpg');r.resolution_x,r.resolution_y=im.size;r.resolution_percentage=100;r.fps=walk.FPS;S.frame_start=1;S.frame_end=b-a;S.view_settings.view_transform='Standard'
    q=S.sequence_editor_create();q=q.strips if hasattr(q,'strips') else q.sequences;s=q.new_image('walk',f'{SRC}/f{a:05d}.jpg',1,1)
    for i in range(a+1,b):s.elements.append(f'f{i:05d}.jpg')
    try:s.frame_final_duration=b-a
    except Exception:s.right_handle=b-a+1
    s.blend_type='ALPHA_OVER'
    for f,v in((1,0),(1+int(.6*walk.FPS),1),(b-a-int(.9*walk.FPS),1),(b-a,0)):s.blend_alpha=v;s.keyframe_insert('blend_alpha',frame=f)
    m=r.image_settings
    if hasattr(m,'media_type'):m.media_type='VIDEO'
    m.file_format='FFMPEG';e=r.ffmpeg;e.format='MPEG4';e.codec='H264';e.constant_rate_factor='PERC_LOSSLESS';e.ffmpeg_preset='GOOD';e.gopsize=48;r.use_file_extension=False;r.filepath=OUT;bpy.ops.render.render(animation=True)
print(f'\n>>> Video saved: {OUT} ({os.path.getsize(OUT)/1e6:.0f} MB, {T:.0f} seconds)')
