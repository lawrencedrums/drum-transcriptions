\version "2.24.0"

\header {
  title = "Essential HH Patterns"
  subtitle = "Kick Melodies"
  composer = "JP Bouvet"
  tagline = ##f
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

% One groove = one numbered bar with its own repeat signs,
% drawn as a small score so it can sit inside a page column.
% Write each groove as << { hands } \\ { feet } >>:
% the \\ puts hands in voice 1 (stems up) and feet in voice 2 (stems down).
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
          line-width = 8.4\cm      % column width: two columns per page
          ragged-right = ##f
          \context { \Score \omit BarNumber }
        }
      }
    #}))

% Space between rows in each column
rowGap = 2

% ---------------------------------------------------------------
% The grooves (one bar each, 4/4)
% ---------------------------------------------------------------

grooveOne = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r bd r }
>>

grooveTwo = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r4 bd8 bd r }
>>

grooveThree = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd8 r4 bd8 bd8 r4 }
>>

grooveFour = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r8 bd8 bd4. bd8 }
>>

grooveFive = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd r bd bd bd r bd }
>>

grooveSix = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4. bd8 r8 bd8 r4 }
>>

grooveSeven = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }

  \\
  { \parenthesize bd8 bd r bd r2 }
>>

grooveEight = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { \parenthesize bd4 r8 bd8 bd bd r4 }
>>

% Second column
grooveNine = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8 bd r2 }
>>

grooveTen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8 bd bd4 r4 }
>>

grooveEleven = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8 bd r16 bd8. r4 }
>>

grooveTwelve = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8 bd r8 bd8 r4 }
>>

grooveThirdteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8 bd r8. bd16 r4 }
>>

grooveFourteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8. bd16 r2 }
>>

grooveFifteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8. bd16 bd4 r }
>>

grooveSixteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8. bd16 r16 bd8. }
>>

grooveSeventeen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8. bd16 r8. bd16 r8 bd8 r4 }
>>

grooveEighteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r8. bd16 bd4 r8. bd16 }
>>

grooveNineteen = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r8 bd16 bd r8 bd r4 }
>>

grooveTwenty = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd16 bd r4 bd8 bd8 r4 }
>>

grooveTwentyOne = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd8 r8. bd16 r16 bd bd r4 }
>>

grooveTwentyTwo = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd16 bd r4 bd16 bd r2 }
>>

grooveTwentyThree = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd4 r16 bd16 bd8 bd4 r4}
>>

grooveTwentyFour = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd16 bd16 r bd8 bd16 bd8 bd16 bd r16 bd8 bd16}
>>

grooveTwentyFive = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd bd16 bd8 bd16 r bd bd8 bd16 bd8 bd16}
>>

grooveTwentySix = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd16 bd8 bd16 bd8 bd16 bd r bd bd8 bd16 bd8 bd16 }
>>

grooveTwentySeven = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { bd8 bd16 bd r bd bd8 bd16 bd8 bd16 bd8 bd16 bd16 }
>>

grooveTwentyEight = \drummode <<
  { hhc8 hhc <sn hhc> hhc hhc hhc <sn hhc> hhc }
  \\
  { r16 bd bd8 bd16 bd8 bd16 bd8 bd16 bd r bd bd8 }
>>

% ---------------------------------------------------------------
% Page layout: two columns, 1–6 on the left, 7–12 on the right
% ---------------------------------------------------------------

% ---- Page 1 ----
\markup \fill-line {
  \column {
    \groove "1." #grooveOne    \vspace #rowGap
    \groove "2." #grooveTwo    \vspace #rowGap
    \groove "3." #grooveThree  \vspace #rowGap
    \groove "4." #grooveFour   \vspace #rowGap
    \groove "5." #grooveFive   \vspace #rowGap
    \groove "6." #grooveSix    \vspace #rowGap
    \groove "7." #grooveSeven  \vspace #rowGap
    \groove "8." #grooveEight
  }
  \column {
    \groove "9."  #grooveNine      \vspace #rowGap
    \groove "10." #grooveTen       \vspace #rowGap
    \groove "11." #grooveEleven    \vspace #rowGap
    \groove "12." #grooveTwelve    \vspace #rowGap
    \groove "13." #grooveThirdteen \vspace #rowGap
    \groove "14." #grooveFourteen  \vspace #rowGap
    \groove "15." #grooveFifteen   \vspace #rowGap
    \groove "16." #grooveSixteen   \vspace #rowGap
    \groove "17." #grooveSeventeen
  }
}

% ---- Page 2 ----
\pageBreak
\markup \fill-line {
  \column {
    \groove "18." #grooveEighteen     \vspace #rowGap
    \groove "19." #grooveNineteen     \vspace #rowGap
    \groove "20." #grooveTwenty       \vspace #rowGap 
    \groove "21." #grooveTwentyOne    \vspace #rowGap
    \groove "22." #grooveTwentyTwo    \vspace #rowGap
    \groove "23." #grooveTwentyThree  \vspace #rowGap
    \groove "24." #grooveTwentyFour   \vspace #rowGap
    \groove "25." #grooveTwentyFive   \vspace #rowGap
    \groove "26." #grooveTwentySix
  }
  \column {
    \groove "27." #grooveTwentySeven  \vspace #rowGap
    \groove "28." #grooveTwentyEight
  }
}

% ------------------------------------
% Ghost notes session
% ------------------------------------
gnOne = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd4 r bd r }
>>

gnTwo = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8 bd r4 bd8 bd r }
>>

gnThree = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd4 r8 bd bd4 r8 bd }
>>

gnFour = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8 bd r4 r2 }
>>

gnFive = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd4 r r8 bd8 r4 }
>>

gnSix = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8 bd r4 bd8 r4 }
>>

gnSeven = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r4 r2 }
>>

gnEight = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r4 r8 bd r4 }
>>

gnNine = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r8 bd r bd r4 }
>>

gnTen = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc8 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r8. bd16 r8 bd r4 }
>>

gnEleven = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r16 bd8. r8 bd r4 }
>>

gnTwelve = \drummode <<
  { hhc16 \parenthesize sn hhc8 <sn hhc> hhc16 \parenthesize sn16 hhc16 \parenthesize sn16 hhc8 <sn hhc> hhc16 \parenthesize sn }
  \\
  { bd8. bd16 r4 r8. bd16 r4 }
>>

gnThirdteen = \drummode <<
  { hhc16 \parenthesize sn <\parenthesize sn hhc>8 <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16 hhc8 hhc <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16 }
  \\
  { bd8. bd16 r4 r r }
>>

gnFourteen = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc16 \parenthesize sn <\parenthesize sn hhc>8 hhc
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r r }
>>

gnFifteen = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 <\parenthesize sn hhc>16 \parenthesize sn hhc8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r r }
>>

gnSixteen = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 hhc16 \parenthesize sn <sn hhc>8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r r }
>>

gnSeventeen = \drummode <<
  { 
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16 hhc8 hhc
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 bd r }
>>

gnEighteen = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc16 \parenthesize sn <\parenthesize sn hhc>8 hhc
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r16 bd8. r4 }
>>

gnNineteen = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 <\parenthesize sn hhc>16 \parenthesize sn16 hhc8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r8 bd8 r4 }
>>

gnTwenty = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 <\parenthesize sn hhc>16 \parenthesize sn16 hhc8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r8 bd8 r4 }
>>

gnTwentyOne = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 r8. bd16 r4 }
>>

gnTwentyTwo = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn hhc8 hhc
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r16 bd8. bd4 r4 }
>>

gnTwentyThree = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc16 \parenthesize sn16 <\parenthesize sn hhc>8 hhc
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r8 bd8 r16 bd8. r4 }
>>

gnTwentyFour = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 <\parenthesize sn hhc>16 \parenthesize sn16 hhc8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r8. bd16 r8 bd8 r4 }
>>

gnTwentyFour = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> hhc8 <\parenthesize sn hhc>16 \parenthesize sn16 hhc8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r8. bd16 r8 bd8 r4 }
>>

gnTwentyFive = \drummode <<
  {
    hhc16 \parenthesize sn <\parenthesize sn hhc>8 <sn hhc> hhc8
    hhc16 \parenthesize sn <\parenthesize sn hhc>8
    <sn hhc> <\parenthesize sn hhc>16 \parenthesize sn16
  }
  \\
  { bd8. bd16 r4 bd8. bd16 r4 }
>>

% ---- Page 3 ----
\pageBreak
\markup \fill-line { \bold "Ghost notes" }
\markup \vspace #2
\markup \fill-line {
  \column {
    \groove "1." #gnOne   \vspace #rowGap
    \groove "2." #gnTwo   \vspace #rowGap
    \groove "3." #gnThree \vspace #rowGap
    \groove "4." #gnFour  \vspace #rowGap
    \groove "5." #gnFive  \vspace #rowGap
    \groove "6." #gnSix   \vspace #rowGap
    \groove "7." #gnSeven \vspace #rowGap
    \groove "8." #gnEight \vspace #rowGap
    \groove "9." #gnNine
  }
  \column {
    \groove "10." #gnTen       \vspace #rowGap
    \groove "11." #gnEleven    \vspace #rowGap
    \groove "12." #gnTwelve    \vspace #rowGap
    \groove "13." #gnThirdteen \vspace #rowGap
    \groove "14." #gnFourteen  \vspace #rowGap
    \groove "15." #gnFifteen   \vspace #rowGap
    \groove "16." #gnSixteen   \vspace #rowGap
    \groove "17." #gnSeventeen \vspace #rowGap
    \groove "18." #gnEighteen
  }
}

% ---- Page 4 ----
\pageBreak
\markup \fill-line {
  \column {
    \groove "19." #gnNineteen 	 \vspace #rowGap
    \groove "20." #gnTwenty 	 \vspace #rowGap
    \groove "21." #gnTwentyOne   \vspace #rowGap
    \groove "22." #gnTwentyTwo   \vspace #rowGap
    \groove "23." #gnTwentyThree \vspace #rowGap
    \groove "24." #gnTwentyFour  \vspace #rowGap
    \groove "25." #gnTwentyFive
  }
  \column {
  }
}