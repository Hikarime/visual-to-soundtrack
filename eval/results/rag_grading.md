# RAG grading sheet

Score each item with the rules in `eval/rag_questions.json` and record it in `rag_scores.json` under its label.

## A01 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages do not contain information about how much Spotify pays per stream for a song.


## A02 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No, Creative Commons licenses are irrevocable, meaning once you have received material under a CC license, you will always have the right to use it under those terms even if the author changes their mind [1, 2].

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing

## A03 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

If you remix, transform, or build upon the material by using a CC BY-SA 4.0 track in your video, you must distribute your contributions under the same license [2]. However, this app's export rules state that tracks under any license other than CC BY 4.0, CC BY-NC 4.0, or CC0 1.0 are not exported, and the app only explains why [APP RULES]. This is not legal advice.

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A04 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Under [CC BY-NC 4.0], you may not use the material for commercial purposes [1]. CC's NonCommercial licenses prohibit uses primarily intended for or directed toward commercial advantage or monetary compensation [4]. However, under [APP RULES], CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use, with attribution. This is not legal advice.

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate

## A05 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

Yes, all CC licenses terminate if you fail to follow the license conditions, meaning you lose your rights to use the material [4]. For CC BY 4.0, your rights are automatically reinstated if you correct the failure within 30 days of discovering the violation [4].

- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic

## A06 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

All CC licenses terminate if you fail to follow the license conditions, meaning you lose your rights to use the material [4]. For CC BY 4.0, your rights are automatically reinstated if you correct the failure within 30 days of discovering the violation [4].

- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic

## A07 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Yes, you are free to share and redistribute the song in any medium or format, provided you give appropriate attribution and follow the license terms [1, 2]. However, incorporating CC BY-ND music as background music in a video is generally considered an adaptation, and the ND restriction does not allow you to distribute modified material [2, 4]. Additionally, under the app rules, tracks under any license other than CC BY 4.0, CC BY-NC 4.0, and CC0 1.0 are not exported [APP RULES].

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A08 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

When incorporating music in a video, you should include attribution in the description box whenever reasonable [1], [3]. Your attribution should follow the TASL acronym, including the Title, Author, Source, and License [1], [5]. For example, provide the title of the work, the author's name, a link to the source and author's page, and state the specific CC license linked to its deed [1].

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [3] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Recommended Practices for Attribution — Basic components of attribution: Whenever you are reusing CC licensed works, we recommend that the attribution include the **T**itle, **A**uthor, **S**ource, and **L**icense. This is true whether you’re sharing the work as-is or if you have made an adaptation. To remember these attribution elements, it’s helpful to think of the acronym: **TASL**.  Let’s now go through **TASL** — we will explain each element in more detail:  **Title**: What is the name of the work?   If a title was provided for the work, include it as a part of the attribution. Sometimes a title is not provided; in that case, there’s no need to mention the tit

## A09 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes, you can use a CC0 track in a commercial video without asking permission [1]. The CC0 1.0 license waives copyright and related rights, allowing commercial use [1], and does not legally require you to credit the artist, though our app rules still apply app-level crediting [APP RULES].

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.

## A10 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes, you can use a CC0 track in a commercial video without asking permission [1]. CC0 waives all copyright and related rights, allowing the work to be used for commercial purposes [1, 3]. Regarding attribution, the license itself does not legally require you to credit the artist [1, 3], but this app still credits the source [APP RULES].

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.
- [3] CC0 1.0 — Legal Code — CC0 1.0 Universal > Statement of Purpose: The laws of most jurisdictions throughout the world automatically confer exclusive Copyright and Related Rights (defined below) upon the creator and subsequent owner(s) (each and all, an "owner") of an original work of authorship and/or a database (each, a "Work").  Certain owners wish to permanently relinquish those rights to a Work for the purpose of contributing to a commons of creative, cultural and scientific works ("Commons") that the public can reliably and without fear of later claims of infringement build upon, modify, incorporate in other works, reuse and redistribute as freely as po

## A11 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

Yes, all Creative Commons licenses terminate if you fail to follow the license conditions, such as the attribution requirement [4]. For CC BY 4.0, your rights are automatically reinstated if you correct the failure within 30 days of discovering the violation [4].

- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic

## A12 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

When incorporating music in a video, you should include attribution in the description box using the TASL method: Title, Author, Source, and License [1]. Provide enough information so users can find the specific song [4].

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a bad attribution of background music in a podcast or a video: A bad attribution is one where you do not provide enough information for a user to find the music you are using. The following is a bad attribution for the same song:  In the description box, it says: “ Creative Commons music.”  *Let’s go through TASL:*   **T**itle? Title is not noted   **A**uthor? Author is not noted   **S**ource? Source is not noted; users cannot find the specific song used in the podcast   **L**icense? No information on the CC license  The attribution information is not sufficient for people to find the song you have re-used.

## A13 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not contain information about how many years copyright in a sound recording lasts in Malaysia.


## A14 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

CC BY 4.0 allows you to share and adapt the material for any purpose, even commercially [1]. In contrast, CC BY-NC 4.0 prohibits using the material for commercial purposes [4]. Both licenses require you to give appropriate attribution [2, 4]. Additionally, this app permits exporting CC BY 4.0 tracks for any use, while CC BY-NC 4.0 tracks can only be exported for personal or non-commercial use [APP RULES].

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A15 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

To use a CC BY 4.0 song in your YouTube video, you must give appropriate credit, provide a link to the license, indicate if changes were made, and ensure you do not apply legal terms or technological measures that restrict others [1]. You are free to share and adapt the material for any purpose, including commercially [2]. Additionally, this app lets you export CC BY 4.0 tracks for any use while requiring attribution [APP RULES].

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.

## A16 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

CC BY-SA 4.0 works for publishing a video with background music, because incorporating music into a video is considered an adaptation and ND licenses do not allow adaptations [5], whereas SA allows adaptations under the same license [4].

- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A17 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages and app rules do not contain information about how much Spotify pays per stream for a song.


## A18 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Under [CC BY-ND 4.0], you are free to share, copy, and redistribute the material in any medium for any purpose with appropriate attribution, and incorporating it as background music in a video is generally considered an adaptation [1, 2, 4]. However, ND licenses do not allow you to distribute modified or adapted material [2, 4, 5]. Therefore, you cannot publish the video if using the song constitutes a prohibited adaptation, unless permitted by exceptions like fair use or separate permission [4]. Furthermore, [APP RULES] state that tracks under any license other than CC BY 4.0, CC BY-NC 4.0, or CC0 1.0 are not exported by the app, and syncing music to a video is treated as creating an adaptation.

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Creative Commons FAQ — For Licensees > Combining and adapting CC material > If I derive or adapt material offered under a Creative Commons license, which CC license(s) can I use?: The BY-ND and BY-NC-ND licenses do not permit distribution of adaptations (also known as remixes or derivative works), and prohibits the creation of adaptations under the pre-4.0 versions of those licenses. Since you may not share remixes of these materials at all, there is no compatibility with other licenses. (Note that the ND licenses do allow you to reproduce the material in unmodified form together with other material in a collection, as indicated in the next FAQ.)  - **Adapter’s license chart**  The chart below details the CC license(s) you may use as your adapter’s license. When creatin

## A19 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

When incorporating music in a video, you should provide attribution in the description box and, when reasonable, in the video recording itself [1], [3]. Your attribution should follow the TASL acronym, including the Title of the work, the Author, links to the Source, and the specific License (such as a link to the license deed) [1], [2], [5]. A bad attribution fails to provide enough information for users to find the specific music [4].

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [2] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you are not adding new elements to the music: When you re-use music without adding new elements to it, you are not making an adaptation. In that case, you can rely on any of the CC licenses, including CC BY-ND and CC BY-NC-ND. We recommend providing attribution information in writing.  On this Wikipedia page, you can see an example of great attribution for the sharing another soundtrack, “Night Owl” by Broke for Free, when it’s without adaptation.  *Let’s go through TASL:*  **T**itle? Title of the work, “Night Owl,” is noted  **A**uthor? "Broke for Free," noted and linked to the author’s webpage  **S**ource? A link is provided for the sou
- [3] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a bad attribution of background music in a podcast or a video: A bad attribution is one where you do not provide enough information for a user to find the music you are using. The following is a bad attribution for the same song:  In the description box, it says: “ Creative Commons music.”  *Let’s go through TASL:*   **T**itle? Title is not noted   **A**uthor? Author is not noted   **S**ource? Source is not noted; users cannot find the specific song used in the podcast   **L**icense? No information on the CC license  The attribution information is not sufficient for people to find the song you have re-used.
- [5] Recommended Practices for Attribution — Basic components of attribution: Whenever you are reusing CC licensed works, we recommend that the attribution include the **T**itle, **A**uthor, **S**ource, and **L**icense. This is true whether you’re sharing the work as-is or if you have made an adaptation. To remember these attribution elements, it’s helpful to think of the acronym: **TASL**.  Let’s now go through **TASL** — we will explain each element in more detail:  **Title**: What is the name of the work?   If a title was provided for the work, include it as a part of the attribution. Sometimes a title is not provided; in that case, there’s no need to mention the tit

## A20 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not contain information about how many years copyright in a sound recording lasts in Malaysia.


## A21 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes, you can use a CC0 track in a commercial video without asking permission [1]. The CC0 license waives all copyright and related rights worldwide [1]. Regarding credit, the CC0 license itself does not legally require attribution, though you must not imply endorsement by the author [2]. However, under the app rules, the app still credits the source for CC0 1.0 tracks [APP RULES].

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.
- [2] CC0 1.0 — Deed — Other Information: 1. In no way are the patent or trademark rights of any person affected by CC0, nor are the rights that other persons may have in the work or in how the work is used, such as publicity or privacy rights. 2. Unless expressly stated otherwise, the person who associated a work with this deed makes no warranties about the work, and disclaims liability for all uses of the work, to the fullest extent permitted by applicable law. 3. When using or citing the work, you should not imply endorsement by the author or the affirmer.  Creative Commons is the nonprofit behind the open licenses and other legal 

## A22 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

To use a CC BY 4.0 song in your video, you must give appropriate credit, provide a link to the license, and indicate if changes were made without suggesting the licensor endorses you [1]. You must also ensure that you do not apply legal terms or technological measures that restrict others from doing what the license permits [1].

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A23 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not contain information about the duration of copyright for sound recordings in Malaysia.


## A24 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Yes, you are free to share and copy the material in video format, provided you give appropriate credit [1], [2]. However, incorporating CC BY-ND music as background music in a video is generally considered an adaptation [4]. The ND (NoDerivatives) license does not allow you to distribute modified or adapted material unless authorized by law or with the author's permission [2], [4]. Additionally, according to APP RULES, tracks under any license other than CC BY, CC BY-NC, or CC0 are not exported by the app, and syncing music to a video is treated as creating an adaptation [APP RULES].

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A25 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

CC BY 4.0 allows you to share and adapt the music for any purpose, even commercially [1]. In contrast, CC BY-NC 4.0 prohibits using the material for commercial purposes [4].

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A26 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

To use a CC BY 4.0 song in your YouTube video, you must give appropriate credit, provide a link to the license, indicate if changes were made, and ensure you do not apply legal terms or technological measures that restrict others [1]. You are free to share and adapt the material for any purpose, including commercially [2]. Additionally, this app lets you export CC BY 4.0 tracks for any use while requiring attribution [APP RULES].

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.

## A27 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

A CC BY-SA 4.0 song works for you, as CC BY-SA 4.0 allows you to adapt and build upon the material [3, 4]. In contrast, a CC BY-ND 4.0 song does not work because incorporating music as background music in a video is considered an adaptation, and ND licenses do not allow you to distribute modified or adapted material [2, 5].

- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-SA 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A28 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

If you adapt or build upon the CC BY-SA 4.0 track, you must distribute your contributions under the same license [2], [4]. However, this app's rules state that tracks under any license other than CC BY 4.0, CC BY-NC 4.0, or CC0 1.0 are not exported by the app [APP RULES].

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] About CC Licenses — The CC Licenses: - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. CC BY includes the following elements:   - BY  Credit must be given to you, the creator. - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. If you remix, adapt, or build upon the material, you must license the modified material under the same or a com

## A29 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages do not contain information about how much Spotify pays per stream for a song.


## A30 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

CC BY 4.0 allows you to share and adapt the material for any purpose, even commercially [1]. In contrast, CC BY-NC 4.0 restricts your use to noncommercial purposes only [4], meaning it is not primarily intended for or directed towards commercial advantage or monetary compensation [5]. Both licenses require attribution [2, 4]. Under app rules, CC BY 4.0 tracks can be exported for any use, while CC BY-NC 4.0 tracks can only be exported for personal or non-commercial use [APP RULES].

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] About CC Licenses — The CC Licenses:  Only noncommercial use of your work is permitted.  *Noncommercial means not primarily intended for or directed towards commercial advantage or monetary compensation.* - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format for noncommercial purposes only if attribution is given to the creator. If you remix, adapt, or build upon the material, you must license the modified material under the same or a compatible license. CC BY-NC-SA includes the following elements:   - BY  Credit must be given to you, the creator.  - NC   Only noncommercia

## A31 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No, Creative Commons licenses are irrevocable, meaning once you have received material under a CC license, you will always have the right to use it under those terms even if the author changes their mind [1, 2].

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing

## A32 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Under the CC BY-NC 4.0 license, you may not use the material for commercial purposes [1]. CC's NonCommercial licenses prohibit uses primarily intended for or directed toward commercial advantage or monetary compensation [4]. Furthermore, the app rules state that CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use [APP RULES].

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate

## A33 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Under [CC BY-NC 4.0], you may not use the material for commercial purposes [1]. CC's NonCommercial licenses prohibit uses primarily intended for or directed toward commercial advantage or monetary compensation [4]. However, the app rules state that CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use, with attribution [APP RULES].

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate

## A34 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No, Creative Commons licenses are irrevocable, meaning that once you receive material under a CC license, you will always have the right to use it under those terms even if the author changes their mind [1], [2], [3].

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing
- [3] Creative Commons FAQ — General License Information > How do CC licenses operate?: CC licenses are operative only when applied to material in which a copyright exists, and even then only when a particular use would otherwise not be permitted by copyright. Note that the latest version of CC licenses also applies to rights similar to copyright, such as neighboring rights and sui generis database rights. Learn more about the scope of the licenses. This means that CC license terms and conditions are **not** triggered by uses permitted under any applicable exceptions and limitations to copyright, nor do license terms and conditions apply to elements of a licensed work that are in

## A35 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original [2]. This app's rules state that tracks under any other license besides CC BY 4.0, CC BY-NC 4.0, and CC0 1.0 are not exported, meaning this app cannot export your video [APP RULES].

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A36 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

A CC BY-SA 4.0 song works for you, but a CC BY-ND 4.0 song does not. Using music as background music in a video is considered an adaptation [5]. While CC BY-ND 4.0 does not allow you to distribute modified or adapted material [2], CC BY-SA 4.0 allows you to adapt the material as long as you share your contributions under the same license and provide attribution [3, 4].

- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-SA 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
