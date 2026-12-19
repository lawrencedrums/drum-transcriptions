\version "2.24.0"

\header {
  title = "Bitches"
  composer = "Louis Cole"
}

% Custom notehead positions (0 = middle line B4)
% hi-hat on G5, ride on F5 (top line), crash on A5 (ledger line),
% closed HH = plain x, open HH = circled x
#(define rock-drums '(
  (closedhihat  cross   #f  5)
  (openhihat    xcircle #f  5)
  (pedalhihat   cross   #f -5)
  (ridecymbal   cross   #f  4)
  (crashcymbal  cross   #f  6)
  (snare        default #f  1)
  (hightom      default #f  3)
  (lowmidtom    default #f  2)
  (highfloortom default #f -1)
  (bassdrum     default #f -3)))

% Hands: hi-hat, ride, crashes, snare, toms (stems up)
up = \drummode {
  % \autoLineBreaksOff  % only break where \break is written: 4 bars per row
  % Intro
  sn16 sn sn sn   sn sn sn sn   sn sn sn sn   sn sn sn sn |
  sn16 sn sn sn   sn sn sn sn   sn sn sn sn   sn sn sn sn |
  
  cymc8-> hhc   <sn hho> hhc16 \parenthesize sn16 hho16  \parenthesize sn16 <\parenthesize sn hhc>8   <sn hho> hhc16 \parenthesize sn |
  hho16  \parenthesize sn16 <\parenthesize sn hhc>8 <sn hho> hhc16 \parenthesize sn16   hho16 \parenthesize sn16  hhc8 <sn hho> sn16 sn16 |
  hho8 hhc   <sn hho> hhc16 \parenthesize sn16 hho16  \parenthesize sn16 <\parenthesize sn hhc>8   <sn hho> hhc16 \parenthesize sn |
  hho16  \parenthesize sn16 <\parenthesize sn hhc>8 <sn hho> hhc16 \parenthesize sn16   hho16 \parenthesize sn16  hhc8 <sn hho> sn16 sn16 |
}

% Feet: kick drum and hi-hat pedal (stems down)
down = \drummode {
  % Intro
  r1 | r1 |
  
  bd8. bd16 r8 bd8    r8. bd16 r4 |
  r8. bd16 r16 bd 8.  bd8 bd16 bd16 r16 bd8. |
  bd8. bd16 r8 bd8    r8. bd16 r4 |
  r8. bd16 r16 bd 8.  bd8 bd16 bd16 r16 bd8. |
}

\score {
  \new DrumStaff \with {
    instrumentName = "Drums"
    drumStyleTable = #(alist->hash-table rock-drums)
  } <<
    \tempo 4 = 120
    \time 4/4
    \new DrumVoice { \voiceOne \up }
    \new DrumVoice { \voiceTwo \down }
  >>
  \layout { ragged-last = ##t }  % keep the short last row at normal bar width
  \midi { }
}