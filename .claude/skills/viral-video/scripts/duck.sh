#!/bin/bash
# duck.sh VOICE MUSIC OUT.wav : only the voice band of the music (1.5-4 kHz) dips most while someone speaks (measured with a loud test tone: -13 dB there, -9 dB elsewhere). Tune the ratios by ear
ffmpeg -nostdin -v error -y -i "$1" -i "$2" -filter_complex "
[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=3[v][k1][k2];
[1:a]aresample=48000,aformat=channel_layouts=stereo,acrossover=split=1500 4000:order=4th[lo][mid][hi];
[mid][k1]sidechaincompress=threshold=.02:ratio=6:attack=20:release=250[m];
[lo][hi]amix=2:normalize=0[r];[r][k2]sidechaincompress=threshold=.03:ratio=2:attack=20:release=250[r2];
[m][r2]amix=2:normalize=0,volume=-8dB[mu];[v][mu]amix=2:normalize=0:duration=first,alimiter=limit=.9:level=disabled[o]" -map "[o]" -ar 48000 "$3"
