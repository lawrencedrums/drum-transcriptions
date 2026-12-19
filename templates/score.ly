\version "2.24.0"

\header {
  title = "Song Title"
  composer = "Artist"
  % Uncomment and edit if the chart uses extra cymbals:
  % subtitle = \markup \small "x = closed HH  ⊗ = open HH"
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
  % Intro
  hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc |
}

% Feet: kick drum and hi-hat pedal (stems down)
down = \drummode {
  % Intro
  bd4 r bd r |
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
  \layout { ragged-last = ##t }
  \midi { }
}
