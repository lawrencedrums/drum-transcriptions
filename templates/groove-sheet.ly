\version "2.24.0"

\header {
  title = "Groove Sheet"
  subtitle = "Subtitle"
  composer = "Source"
  tagline = ##f
}

% Custom notehead positions (0 = middle line B4)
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

% One groove = one bar, drawn as a small score that fits in a page column.
% Usage (inside \markup): \groove "1." #grooveOne
#(define-markup-command (groove layout props num music) (markup? ly:music?)
   (interpret-markup layout props
    #{
      \markup \score {
        \new DrumStaff \with {
          instrumentName = #num
          drumStyleTable = #(alist->hash-table rock-drums)
        } \drummode {
          \time 4/4
          #music
          \bar "||"
        }
        \layout {
          indent = 0.9\cm
          line-width = 8.4\cm      % two columns per page
          ragged-right = ##f
          \context { \Score \omit BarNumber }
        }
      }
    #}))

rowGap = 2

% ---------------------------------------------------------------
% Shared hand pattern: write it once, change only the feet per groove
% ---------------------------------------------------------------
hands = \drummode { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }

% \kick { feet } puts the shared hands (voice 1) over these feet (voice 2)
kick = #(define-music-function (feet) (ly:music?)
  #{ << \hands \\ $feet >> #})

% For a second section with different hands, define e.g. ghostHands and a
% matching function:
% ghostKick = #(define-music-function (feet) (ly:music?)
%   #{ << \ghostHands \\ $feet >> #})

grooveOne = \kick \drummode { bd4 r bd r }
grooveTwo = \kick \drummode { bd4 r bd8 bd r }
grooveThree = \kick \drummode { bd8 bd r4 bd8 bd r4 }
grooveFour = \kick \drummode { bd4 r8 bd bd4. bd8 }

% ---------------------------------------------------------------
% Layout: two columns per page; keep columns balanced
% ---------------------------------------------------------------
\markup \fill-line {
  \column {
    \groove "1." #grooveOne   \vspace #rowGap
    \groove "2." #grooveTwo
  }
  \column {
    \groove "3." #grooveThree \vspace #rowGap
    \groove "4." #grooveFour
  }
}
