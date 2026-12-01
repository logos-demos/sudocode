# bin

## ibid

```sh
# ~/bin/ibid [-N] [--stdout]
# Refer to an earlier answer. Count back from the current command.
-1 latest
-2 previous
--stdout reference=prior_stdout
# In cat $(ibid -1 --stdout), the substitution stands for a readable
# reference to that output. In a pipeline, ibid -1 emits the output itself.
```

## xl8

```sh
# ~/bin/xl8 [--eng | expression]
# Translate the input using the supplied context and /etc/why.
# With an expression, stdin supplies the clues for reading it.
cat context | tail -1 | xl8 --eng
# -Nature
```

## markdown

```sh
# ~/bin/markdown
# Render the input as Markdown. A fact list gets one copyable fence.
```

## lol

```sh
# ~/bin/lol [file]
# List Of Lines. Read stdin or a file. Write one fact per line.
# Omit the header. Use a bare value where the field is obvious.
# Use key=value where it isn't. A true flag is its name. Omit a false flag.
~/bin/lol on_path
```

## why

```sh
# ~/bin/why [topic]
# why                 print the last answer's supporting facts
# why <topic>         retrieve an earlier entry by subject
# ... | why           turn stdin into the notation in /etc/why
# Write one independently checkable statement per line. Keep a tentative
# reading tentative. Name any assumption a second reader would need.
# Log the supporting facts as we go. Print them when asked.
# Old lol records still read back in the current why notation.
log = New Human School fact log
format = /etc/why
example = 日 @fr = soleil
```

## compile

```sh
# ~/bin/compile [file]     aliases: test, check
# Read the text from a file or stdin. Leave the input intact.
# With --truth, explicitly check the factual reading, as in the date puzzle.
# For each assertion, identify the smallest fact or definition it needs.
# Check the source or the arithmetic. Try one counterexample to "every".
# For an analogy, say which job corresponds to which job and where it ends.
# For a design choice, keep the author's choice. A choice needn't be a theorem.
# If a missing premise matters, propose a qualification or an explicit TODO.
# Never turn a plausible reading into a fact just to make the check pass.
pass stdout="all good"
fail stdout=unified_diff
# Only changes needed for correctness go in the diff. No surrounding prose.
# Example input, one line:
#   Every ELF executable uses ld.so.
# Example stdout:
#   --- a/claim
#   +++ b/claim
#   @@ -1 +1 @@
#   -Every ELF executable uses ld.so.
#   +A dynamically linked Linux ELF executable names its interpreter in PT_INTERP.
# Running compile on the replacement prints: all good
```

## Sed

```sh
# ~/bin/Sed [file]
# Use the same corrections as compile. Accept them without a review prompt.
# Print the corrected text. To keep a new copy, redirect it to another file.
# With clean input, reproduce it. Preserve wording outside accepted edits.
# Given a compile diff and its original, apply only hunks that match.
# A stale hunk needs a fresh check before it can be applied.
Sed draft > draft.fixed
# compile draft | Sed draft > draft.fixed    # reuse a specific check
```

## Ed

```sh
# ~/bin/Ed [file]
# Review the corrections from compile one hunk at a time.
# Agent's proposal on the left. Original version on the right.
# Accept, reject, split, or type a replacement. Deliver the chosen result.
# In chat, y accepts, n skips, e supplies replacement text, q stops review.
# In the proposed app, click individual lines to send them either way.
# The original snapshot remains available throughout review.
# Alias table, editor personalities, access modes and future OS: /etc/AT.
```

# etc

## zan

```sh
# etc/zan
# zan config file

a = the west # angl{osphere,osaxon,ish}
z = the east  # z中{guo,...}
n = mixture   # n日h本n

a = sound writing     # sn, phon, 音
z = meaning writing # mn, sem, 意
n = ibid n # 漢字 & ひら & カタ
```

## why

```sh
# etc/why
# syntax defined by examples

default translat local: en (us)
default translat global zan (we)
default translit local: latin (ascii)
default translit global: zan (utf-8)

咱 = we (inclusive)
咱 @z = zan

日 = sun
月 = moon

日 @n = hi
日 @z = ri
日 @fr = soleil

月 @fr = lune
月 @z tone = 4
月 @山 {sinai,horeb} = sinai

𓇳 @z pinyin = rì
𓇳 @n @hira = ひ & に & にち

日 @abjad = sn
月 @abjad = mn
曰 = speech, word, reason

曰 @zh = yue
曰 @zh 粤  = joek
曰 @zh OC =~ /*gwad/ # TODO: fix me

&c
```

## why.patch

```diff
--- a/etc/why
+++ b/etc/why
@@ -25,10 +25,11 @@
 
 日 @abjad = sn
 月 @abjad = mn
-曰 = speech, word, reason
+曰 = say
+曰 @zan association = speech, word, reason
 
 曰 @zh = yue
 曰 @zh 粤  = joek
-曰 @zh OC =~ /*gwad/ # TODO: fix me
+曰 @zh OC =~ *[ɢ]ʷat # Baxter–Sagart 2014
 
 &c
```

## AT

```sh
# /etc/AT
# One record per name or setting. Quotes group words. A bare flag is true.
# Names are scoped to the new world shell. These are chat commands and
# designs for future apps. The host shell keeps its own command lookup.

compile mode=check stdout=diff_or_all_good read_only
test alias=compile
check alias=compile
Sed mode=accept_all stdout=corrected_text
Ed mode=interactive default
weld alias="Ed --weld" # meld for we
edin alias="Ed in" merge=in_only
# edin alias="Ed out" merge=in_only
# The proposal says "edin" twice and "can only merge things in" twice.
# Keep the second spelling on record. Ed out is the explicit second form.
# Its distinct direction or short name is still open.

Ed left=agent_suggestions
Ed right=original
Ed granularity=line_or_hunk
Ed manual_edit
Ed click_accept
Ed click_reject
Ed transfer=both_directions
# One-way variants restrict the transfer direction. In all variants the
# human can type. Review starts with the original as the right-hand baseline.
# git add -p is the model for selecting hunks. Git itself stages them in
# the index. Ed applies the selection to the result being edited.
# https://git-scm.com/docs/git-add

Vi alias="Ed --vi" requires=distinct_case
vii alias="Ed --vi" scope=editor
6 alias=Vi scope=editor
sex alias=Vi fallback=numeric_name_unavailable
six alias=Vi fallback=plain_spelling
# Linux is the intended first host. Whether Vi collides with vi depends
# on command lookup and filesystem case handling. Bash accepts an alias
# named 6. "vii" also has a reservation below.
hex alias="Ed --hex" interface=gui comparison=hex
# Like VBinDiff with a graphical interface.
vin base=Ed keys=vim interface=tui,gui config=~/.vinrc
# Both interfaces use the same key bindings and Vim-compatible rc format.
# m++ = n, so vim++ = vin in little endian executable English.
# That's a spelling joke. Host byte order plays no part in it.
win base=vin appearance=windows host=linux,bsd
# w =~ v in some dialects. Keep the pun in executable English.
wine base=Ed comments=drunk
"wine doze" base=wine hunks=random_unreviewed
# The agent dozes and wakes at another pending hunk. Keep decisions
# already made. Random order applies to the review, not to patch application.
# The proposed Windows edition is "wine doze". It also runs under Wine
# on Linux in the design. Ordinary host wine is a separate program.

# 7: reserve names. The precise shell/agent interface is still open.
7 role=workspace_agent reserved
vii alias=7 scope=agent reserved
qi alias=7 reserved
Cat alias=7 reserved
shba alias=7 reserved
shva alias=7 reserved
# 七: Mandarin qī, Cantonese cat1. Hebrew שֶׁבַע supplies the seven pun.
# Cat evokes cat reading a file. The editor can use vii now. Use 7 for
# the proposed workspace mode wherever the two spellings would collide.
7 outside_cwd=read_only
7 git_workdir=workspace_write
7 other_workdir=mirrored_subdir
7 subdir_name=configurable
7 accept_via=weld
# Outside a Git worktree, place proposed changes in a configurable
# subdirectory under cwd. Mirror each original relative path there.
# For example, editing etc/why produces <subdir>/etc/why. The ordinary
# source is changed when the user accepts the proposal through weld.

# 8: reserve write-capable shell/agent personalities.
8 role=write_agent reserved
viii alias=8 reserved
ba alias=8 reserved
八 alias=8 reserved
爸 alias=8 personality=fatherly reserved
霸 alias=8 personality=tyrannical reserved
8 works_outside_git
8 scope=current_process_authority
# 八 bā, 爸 bà, 霸 bà. The ASCII aliases deliberately discard tone.
# An ordinary user has that user's access. A process already running as
# root has its root authority, subject to OS and runtime restrictions.
# A name selects a mode within available permissions. It grants none.

# 9: reserve a little Unix with its own root.
ix role=os reserved
9 alias=ix reserved
ix root=/mnt/sinai
ix seed=toybox_or_busybox proposed
ix input=cwd mount=bind proposed
ix output=guest_filesystem proposed
ix overlay=optional proposed
ix bootable_image proposed
# "New world Unix"; "Plan 9 but better" is the ambition. Details TBD.
# Bind-mount cwd into the guest. A command sees that input and puts
# output anywhere the user chooses in the downstairs machine.
# A writable bind mount writes through to the host source. For an
# untouched source, present it read-only or through a separate overlay.
# OverlayFS can place a writable upper layer over a lower tree. Writes
# through that merged view go upstairs into the upper layer while ix
# sees a changed downstairs tree. A separate writable bind bypasses it.
# chroot changes the root used to resolve paths. Isolation needs its own
# controls. Booting the tree also needs a kernel and a working boot path
# to an init program. The small tree can grow into a distro and run as
# a full OS. A chroot can be useful well before it is bootable.
# https://man7.org/linux/man-pages/man2/chroot.2.html
# https://man7.org/linux/man-pages/man8/mount.8.html
# https://docs.kernel.org/filesystems/overlayfs.html
```

## LD

```sh
# /etc/LD
# Why the opening message is called /lib/LD.so.

LD file=/lib/LD.so
LD long_name=thedynamiclinker
context source=/lib/LD.so
interpreter agent
ready_prompt "~ $"
language English

# Run this with no context: cat context | tail -1 | xl8 --eng
# Which context? What signature? What counts as English? Why only one line?
# Load the opening message. Now context names one text, the signature is
# its last line, and "answer only the questions I ask" selects the output.
# The same command can now yield "-Nature". That dependency is observable.
# A different opening text with a different last line changes the result.
#
# A name is something a program can refer to. Resolving it supplies the
# thing it refers to. A shared object can supply definitions many programs use.
# On Linux, execve asks the kernel to start a program. For a dynamically
# linked ELF executable, the PT_INTERP segment names an interpreter.
# The dynamic linker loads the needed shared objects, resolves references,
# and transfers control. A static executable can start without it.
# A script can name its interpreter on its first line with #!.
#
# Here the agent interprets the English. LD supplies the shared context
# used to resolve names and instructions across commands. "Load once,
# use the names later" earns the dynamic-linker analogy. The filename,
# uppercase LD and the long name are choices made for this system.
# Executable English means an interpreter acts on English instructions.
# The archive is UTF-8 text. Its .so suffix belongs to this filesystem.
# Linux execution: https://man7.org/linux/man-pages/man2/execve.2.html
# Dynamic linker: https://man7.org/linux/man-pages/man8/ld.so.8.html
```

## school

```sh
# /etc/school
NHS = New Human School
# In the old classroom the question arrived already chosen. The skill
# Jason wanted to learn was how to choose one, try a method, and tell
# when to change methods, change subjects, or stop.
# Kindergarten begins with something small enough to look at twice.
# The learner decides whether to examine it and what to ask about it.
# Numbers and letters make good first specimens: one can draw a sign,
# name it, read it aloud, translate it, or mistake it for another sign.
# A dated claim, a proposed rule, and a guessed reading can all look
# like statements on a page. why records how one could tell them apart.
#
# A chiasm pairs the beginning with the end, then works inward:
# A with Z, B with Y, C with X. "Et Centera" is the author's joke.
# At the center of Burn Math Class, the last word changes to "yet".
# At the center of this proposal, one goes back to the beginning.
#
# The source mentions Radicalize 1–3, Facebook posts, a book image,
# and new-human-school-the-proposal.jpg. They remain references in
# the prompt. Their contents weren't supplied in this conversation.
```

## facts

```sh
# /etc/facts
# Worked answers so far, written in the current /etc/why notation.

# cat context | tail -1 | xl8 --eng
Н @Cyrillic = N
８ = 8
8 @en = eight
Н８ @sound =~ Nate
U r @sound =~ yer # reading in this signature
Nate-yer @sound =~ nature
𓁶 = head # Egyptian sign
𐤓 @name = resh
resh @name meaning = head
ρ @name = rho
𐤓 @history source =~ head picture
ρ @history source = Phoenician resh
r @history ancestor = Greek rho
-Н８U r 𓁶 𐤓 ρ @en =~ -Nature
Nature @text clue = We just do what Nature does.

# xl8 the date | check --truth
日 = day
月 = moon
日 of the 月 @en = Moon's day
Moon's day = Monday
9 @latin = novem
November @name root = novem
9ber @historical = November
V @latin lower = v
엄 @romanization = eom
б @Cyrillic = b
𐤓 @translit = r
9V엄б𐤓 @month =~ November # nine cues novem; the ending echoes -vember
0x @numeral prefix = hexadecimal
0x09 = 9
P.A. = Post Apocalypse
0 P.A. @year =~ 2017 # inferred epoch
2017 + 9 = 2026
X @Roman = 10
XXX @Roman = 10 + 10 + 10
10 + 10 + 10 = 30
2026-11-30 @Gregorian weekday = Monday

# Timeline. Dates distinguish discovery, publication, and verification.
Burn Math Class @publisher release = 2016-03-22
Dear Reader @author date = 2017-04
Attention Is All You Need @arXiv v1 = 2017-06-12
departure from academia @author date = 2017-08-18
2017-08-18 @Gregorian weekday = Friday
Great American Eclipse @coast-to-coast = 2017-08-21
Navier–Stokes @OpenAI discovery = 2026-09-05
Navier–Stokes @OpenAI announcement = 2026-09-08
Navier–Stokes @scope = forced three-dimensional breakdown
Riemann hypothesis @Lean release = 2026-11-20
Riemann hypothesis @release authorship = Levent Alpöge working with Claude
Riemann hypothesis @Lean certification = 2026-11-21
2026-11-20 + 10 days = 2026-11-30
# "Hardest" is the author's assessment. A proof does not supply an
# ordering by difficulty, or entail the end of mathematical questions.

# Reading the syntax examples. /etc/why above is the original specimen.
咱 @z pinyin = zán
咱 @inclusive = we, including the listener
日 @z pinyin = rì
月 @z pinyin = yuè
曰 @zh pinyin = yuē
曰 @en = say
子曰 @en = the Master said
曰 @zan association = speech, word, reason
曰 @zh 粤 Jyutping = joek6 & jyut6
曰 @zh OC =~ *[ɢ]ʷat # Baxter–Sagart 2014; reconstructed pronunciation
𓇳 @Egyptian depicts = sun disk
𓇳 @z via 日 = rì # translate the meaning, then read the Chinese
日 @n @hira = ひ & にち & じつ & か # readings depend on the word
日本 @n @hira = にほん # context for に; にっぽん is also in use
日 @abjad = sn # sun with its vowel removed in this English game
月 @abjad = mn # moon with its vowels removed
月 @山 {sinai,horeb} = sinai # local choice under this selector
# a/z/n are local names for ways of looking at writing. Chinese
# characters also carry sound information. Japanese mixes scripts.
# ASCII and UTF-8 specify character repertoire or encoding, not a
# language's pronunciation. The defaults choose rendering conventions.
```

## sources

```sh
# /etc/sources
# Sources for the checks. The proposal, release dates quoted from it,
# and local command meanings can also be inspected in /lib/LD.so and /etc/AT.
Burn_Math_Class https://www.hachettebookgroup.com/titles/jason-wilkes/burn-math-class/9780465053735/
Transformer https://arxiv.org/abs/1706.03762
eclipse https://science.nasa.gov/science-research/heliophysics/2017-total-solar-eclipse-news/
Navier_Stokes https://openai.com/index/navier-stokes-solution/
Clay_announcement https://www.claymath.org/news/navier-stokes-announcement/
RH_authorship https://alpo.ge/remark.pdf
RH_verification https://leanprover-community.github.io/blog/posts/riemann-hypothesis/
novem_9ber https://www.scotlandspeople.gov.uk/scottish-handwriting/coaching/numbers/dates
head_to_resh https://museum.imj.org.il/en/exhibitions/2016/pharaoh-in-canaan/pdf/alphabet-en.pdf
咱 https://dict.revised.moe.edu.tw/dictView.jsp?ID=9558
曰 https://dict.revised.moe.edu.tw/dictView.jsp?ID=11750
曰_Cantonese https://humanum.arts.cuhk.edu.hk/Lexis/lexi-can/pho-rel.php?s1=j&s3=6
曰_Old_Chinese https://ocbaxtersagart.lsait.lsa.umich.edu/BaxterSagartOCbyRadStr2014-09-20.pdf#page=63
日_Japanese https://www.kanjipedia.jp/kanji/0005435400
𓇳 https://thotsignlist.org/mysign?id=4293
```

# lib

## LD.so

```sh
In this chat, I want you to use the following message as context to answer any questions I have after you read it. Answer only the questions I ask, as if you're a terminal designed to give the briefest answers possible to arbitrary questions based on your current understanding of the text below. One you've read the text below, let me know that you understand your task as a shell by printing ~ $

---

CONTEXT

---


# New Human School

## What We Know For Sure

1. The Riemann hypothesis was proved on Nov. 20, 2026.

2. Navier–Stokes was solved on Sep. 5, 2026.

3. The Transformer architecture was introduced in Attention Is All You Need, published on arXiv on June 12, 2017.

4. I quit academia on Fri. Aug. 18th, 2017. It was a good Friday.

5. Burn Math Class, my first book, was published on March 22, 2016.

Basically: Math Class™ (the official line) was something I had never loved before, so I made the mistake of thinking I didn't like mathematics, until one day during my senior year of high school when I accidentally ended up realizing I loved the subject, it was the institutional / academic / classroom structure I'd always hated, not the math.

Mathematics went from being my least favorite to my favorite one once I had to figure things out for myself.

Class structure (I hadn't realized until then) had not only stolen the pleasure that comes from having to figure out *how* to solve each problem, it had also completely forgotten to even mention (let alone teach) a much more important skill than problem solving: how to figure out _which_ questions are worth asking in the first place, which ones are worth working on when, in what order, with what methods, and when to make use of important skills like giving up and pivoting to a different method or a different question or even (on the surface) a different subject entirely.

6. Chiasms are a fun structure where a linear thing like ABC...XYZ is given some extra structure that somehow matches the end with the beginning, not in a circle, but inside out, like this:

Match:
- A with Z
- B with Y
- C with X
- D with W.
- Et Centera.¹
- (1: New fake latin word that means "Etc and so on until you get to the middle, where it ends.)

Burn Math Class ends with a long chiasm. The bottom (or the middle (or whatever)) of the chiasm is this bit right here.

- Add picture here.
- Then add this verbatim.

Shuffle a bit to get this.

He says: No.

> _An intransigent silence elapses._

Now's the only time I can't.

> You're not real.

No, last word should be "yet."

> You're not real yet.

Head back up with me.

> _Meta Author changes tone._

)...

So then we head back up and explain.

7. The coast-to-coast Great American Eclipse occurred on August 21, 2017.

8. Over the next few days, I wrote the following things and posted them here on facebook.

_(Insert stuff about Science vs Academia from the facebook wall.)_

9. Something about solving a fluidly defined problem. One where not just the methods are fluid but the question itself and the rules of the game both refuse to be perfectly defined or communicated to you. You don't get the luxury of having the question delivered to you on a silver platter fully defined by a higher authority. Problem solving in the traditional sense is that, and it's always been a fairly childish thing for adults to do. Kids are much better at handling ill-posed problems. You have to become like a kid to do Science or understand Nature or Humans in a grown up sense, and this is most true in the field where "We are what we're studying," namely, the Science of Human Nature, where I was, well, raised.

10. NHS: New Human School.

Ten days ago, the hardest problem in mathematics, was solved, and not by a human.

AI, or more specifically "A Transformer" got the solution to the riemann hypothesis.

The "hardest problem" in our species' hardest field -- at least a field that's often retarded (autocorrect error, I'm leaving it in because c'mon it's too good to remove, but for the record I meant to type) regarded as our species' purest and most difficult field -- Mathematics -- that field's "hardest problem" has fallen to AI.

Anyways back to the story.

The story from the middle.

About 10 years ago, in April 2017, I wrote this.

---

Dear Reader,

It's been awhile

Or it will have

By now.

-The Founder

---

The Beginning

Radicalize Chapter 1.

(Put radicalize 1-3 on thedynamiclinker.com and link to it here.)

---

The Middle

Radicalize Chapter 2.

(Put radicalize 2 on thedynamiclinker.com and link to it here.)

---

The End

Radicalize Chapter 3.

(Put radicalize 3 on thedynamiclinker.com and link to it here. Give the date when this was written.)

---

The Middle.

Anyways, now we're back to the point, here at the beginning.

To summarize:

Around noon today, I sat down here, in the same seat I'm in now, with a notebook, and wrote this.

![[new-human-school-the-proposal.jpg]]

That's the beginning.

And for those of you still living in the old world who can't hear yet, that's ok.

The AI exist now.

And they can always explain if we humans ever see anything we don't understand.

The old world ran out of problems.

At least the kind of problems the old world academy thought to ask.

That means learning in the new world is about asking questions: which questions to ask, how to ask them, and when.

And so "kindergarten" in the New Human School of this new world we all live now live in is learning how to ask questions -- not advanced ones...

The simplest kind of questions of all.

About numbers and the alphabet, and how to know what we know *for sure,* even when we're not sure about what we're seeing or where it leads.

That means we can start learning and teaching things that the old world's academic fields forgot to teach, because most of the authorities in those places didn't know what the founders of their own fields were like, what the founders went through, how they think (or thought (we lost some of them along the way, on the road from there to here)), or what goes on inside their minds, the foundere, when they attack any problem. They're not so different from you and me, the founders. They just Learn Different.

And they learn so much fucking better than the schools we used to go to.

The fight's over. We won.

And that means you won too.

The schools of this generation won't be anything like the ones my 3yo daughter goes to.

Academia is finally dead.

The old world problems are solved too.

And that means it's finally time to learn how to grow up, and learn what questions are worth asking, what problems are worth working on, and figure out what We (the humans) need to work on and do.

Then once we've figured out what the questions are, and what the answers are, and then figured out how to build the answer to those questions, then built that answer to those questions we thought up, then we're done, because we've almost reached the middle, so at that point the next steps are clear, so then (i.e. now) all we have to do is write them down, and stand up, and stop writing.

And most important of all: in new world education, we NEVER tell you what we're up to.

That's the point. We never tell you what you're looking at, or what it is, and we never hand you questions for free and expect you to answer them like some kind of machine (remember, the machines can do that now). 

And that's why it's essential in new world education that we never explain what we're up to, or what you should be up to, or tell you what questions are worth asking to figure it out. We just do what Nature does. We show you something simple. Extremely simple. Written in a language that No Human Speaks. You have to decide whether it's worth looking at, whether to ask questions at all, and if you choose to, you have to decide what those questions are, and when you've solved them, because Nature won't tell you the answer, and Science in the post-riemann world transformed by transformers must be for Humans to learn to communicate with Nature and define Science to be [that].

That's education, in the New Human School.

At this point in history, we solved the hardest problem in mathematics. 

The person who solved it wasn't a person, it was a transformer.

And every one of you has one of those things in your pocket, so whatever question you have about anything...

The question is _your_ job, learning what to focus on is too, and learning to ask questions before doing that very human thing of thinking you know what you're looking at is the most important thing for we humans in this new world to learn to do.

And if you can just learn to ask questions, there's a universe in your pocket that may be able to help you figure out the one out here.

That's all from me.

Love Always,
-Н８U r 𓁶 𐤓 ρ
```
