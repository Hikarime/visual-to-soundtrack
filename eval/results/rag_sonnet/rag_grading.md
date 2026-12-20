# RAG grading sheet

Score each item with the rules in `eval/rag_questions.json` and record it in `rag_scores.json` under its label.

## A01 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages and app rules don't say how much Spotify pays per stream, so I can't answer that. They only cover what Creative Commons licenses allow and what this app lets users export.


## A02 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No. CC licenses are irrevocable, so once you have received a song under a CC license you keep the right to use it under those license terms, even if the musician stops distributing it under CC [1]. The musician may stop offering it under CC, but anyone with a copy may keep using and redistributing it under the license terms for the duration of copyright [2]. The license can end only if you breach its terms, and then only for the breaching licensee [3]. A musician can also require that their name be removed from an adaptation they no longer want to be associated with [4]. This is not legal advice.

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing
- [3] Creative Commons FAQ — General License Information > How do CC licenses operate?: CC licenses are operative only when applied to material in which a copyright exists, and even then only when a particular use would otherwise not be permitted by copyright. Note that the latest version of CC licenses also applies to rights similar to copyright, such as neighboring rights and sui generis database rights. Learn more about the scope of the licenses. This means that CC license terms and conditions are **not** triggered by uses permitted under any applicable exceptions and limitations to copyright, nor do license terms and conditions apply to elements of a licensed work that are in
- [4] Creative Commons FAQ — For Licensors > After licensing > What can I do if I offer my material under a Creative Commons license and I do not like the way someone uses it?: If someone has made an adaptation of your CC-licensed work in a way that you no longer wish to be associated with, the adapter must comply with a request that your name be removed. (See Section 3(a)(3) of CC 4.0 legal codes.)  If you believe that someone is using your work in a way that is violating the license terms——for example, not giving correct credit, or using an NC work commercially, we have a guide on license enforcement here: What to do if Your CC-Licensed Work is Misused.

## A03 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

Under CC BY-SA 4.0, if your video remixes or builds upon the track (and the app treats syncing music to video as an adaptation), you must distribute your contributions under the same license (BY-SA) [2][4][5]. You must also give attribution, link to the license, indicate changes, and not add legal or technological restrictions that limit what the license permits [2]. As for export, the app's rules only allow CC BY 4.0, CC BY-NC 4.0, and CC0 1.0 tracks; tracks under any other license, including CC BY-SA 4.0, are not exported and the app only explains why [APP RULES]. So this app would not export your video with a CC BY-SA 4.0 track. This is not legal advice.

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] About CC Licenses — The CC Licenses: - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. CC BY includes the following elements:   - BY  Credit must be given to you, the creator. - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. If you remix, adapt, or build upon the material, you must license the modified material under the same or a com
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A04 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Probably not safely. CC BY-NC 4.0 prohibits uses that are commercial, and the license says you may not use the material for commercial purposes [1]. CC defines this as uses "primarily intended for or directed toward commercial advantage or monetary compensation," and whether a use qualifies depends on the specifics and your intentions [4]. A monetized YouTube video is likely aimed at monetary compensation, so it would likely be treated as commercial. CC cannot say definitively what counts, so if you're unsure, contact the rights holder or choose a work that permits commercial use [4]. If you want commercial use, you must get the licensor's permission first [5]. In this app, CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use, with attribution [APP RULES]. This is not legal advice.

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate
- [5] Creative Commons FAQ — For Licensors > Business models > Can I still make money from a work I make available under a Creative Commons license?: Yes. One of our goals is to encourage creators and rights holders to experiment with new ways to promote and market their work. There are several possible ways of doing this.  CC’s NonCommercial (NC) licenses allow rights holders to maximize distribution while maintaining control of the commercialization of their works. If you want to reserve the right to commercialize your work, you may do this by choosing a license with the NC condition. If someone else wants to use your work commercially and you have applied an NC license to your work, they must first get your permission. As the rights hold

## A05 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

Yes, your license can terminate if you fail to follow its conditions, and attribution is a condition of CC BY [1][2]. Once that happens, you no longer have a license to use the material [4]. Under CC BY 4.0, your rights are automatically reinstated if you correct the failure (for example, by adding proper credit) within 30 days of discovering the violation, whether you found it yourself or someone told you [4]. If you miss that window, you would need the licensor to expressly grant you permission, and you can't just re-download the song to get a new license [4]. You may still be liable for damages for the period you were out of compliance [4]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Legal Code — Attribution 4.0 International > Section 3 – License Conditions.: Your exercise of the Licensed Rights is expressly made subject to the following conditions.  1. **Attribution**.  1. If You Share the Licensed Material (including in modified form), You must:   1.   retain the following if it is supplied by the Licensor  with the Licensed Material:
- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic

## A06 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

Yes, you can lose your license rights: all CC licenses terminate if you fail to follow the license conditions, and CC BY requires attribution (credit, a link to the license, and an indication of changes) [1][4][5]. Under CC BY 4.0, however, your rights are automatically reinstated if you correct the failure within 30 days of discovering the violation, whether you find it yourself or someone tells you [4]. If you miss that window, you would need the licensor to expressly grant permission; you can't just re-download the song to get a new license [4]. You may also still be liable for damages for the period you were out of compliance [4]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic
- [5] Creative Commons FAQ — For Licensees > Attribution > How do I properly attribute material offered under a Creative Commons license?: All CC licenses require users to attribute the creator of licensed material, unless the creator has waived that requirement, not supplied a name, or asked that her name be removed. Additionally, you must retain a copyright notice, a link to the license (or to the deed), a license notice, a notice about the disclaimer of warranties, and a URI if reasonable. For versions prior to 4.0, you must also provide the title of the work. (Though it is not a requirement in 4.0, it is still recommended if one is supplied.)  You must also indicate if you have modified the work—for example, if you have taken

## A07 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Generally no. CC BY-ND 4.0 lets you share the song unmodified, even commercially, with attribution [1][2], but if you remix, transform, or build upon it you may not distribute the modified material [2]. CC's guidance says that using a song as background music in a video is considered an adaptation, which ND licenses do not allow you to publish [4][5]. The exceptions are if a legal exception such as fair use applies, or if you get the author's separate permission [3][4]. In this app, CC BY-ND tracks are not exported, and syncing music to a still image is treated as creating an adaptation [APP RULES]. This is not legal advice.

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-ND 4.0 — Deed — Notices:: You do not have to comply with the license for elements of the material in the public domain or where your use is permitted by an applicable exception or limitation.  No warranties are given. The license may not give you all of the permissions necessary for your intended use. For example, other rights such as publicity, privacy, or moral rights may limit how you use the material.  Creative Commons is the nonprofit behind the open licenses and other legal tools that allow creators to share their work. Our legal tools are free to use.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Creative Commons FAQ — For Licensees > Combining and adapting CC material > If I derive or adapt material offered under a Creative Commons license, which CC license(s) can I use?: The BY-ND and BY-NC-ND licenses do not permit distribution of adaptations (also known as remixes or derivative works), and prohibits the creation of adaptations under the pre-4.0 versions of those licenses. Since you may not share remixes of these materials at all, there is no compatibility with other licenses. (Note that the ND licenses do allow you to reproduce the material in unmodified form together with other material in a collection, as indicated in the next FAQ.)  - **Adapter’s license chart**  The chart below details the CC license(s) you may use as your adapter’s license. When creatin

## A08 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

Use the TASL format in the video's description: Title of the song, Author, Source (a link to the author's or archive's page), and License (e.g., "CC BY 3.0", linked to the license deed) [5]. A good example credits "Day Bird" by Broke for Free with all four elements and links, in both the description box and the recording itself when reasonable [1]. Avoid vague credits like "Creative Commons music," which don't let people find the song [4]. Note that the title is required for CC licenses 3.0 or earlier and optional for 4.0, and if no title was provided you needn't mention one [5]. Also, using a song as background music counts as an adaptation, so ND licenses (CC BY-ND, CC BY-NC-ND) don't permit it [3]. This is not legal advice.

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [3] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a bad attribution of background music in a podcast or a video: A bad attribution is one where you do not provide enough information for a user to find the music you are using. The following is a bad attribution for the same song:  In the description box, it says: “ Creative Commons music.”  *Let’s go through TASL:*   **T**itle? Title is not noted   **A**uthor? Author is not noted   **S**ource? Source is not noted; users cannot find the specific song used in the podcast   **L**icense? No information on the CC license  The attribution information is not sufficient for people to find the song you have re-used.
- [5] Recommended Practices for Attribution — Basic components of attribution: Whenever you are reusing CC licensed works, we recommend that the attribution include the **T**itle, **A**uthor, **S**ource, and **L**icense. This is true whether you’re sharing the work as-is or if you have made an adaptation. To remember these attribution elements, it’s helpful to think of the acronym: **TASL**.  Let’s now go through **TASL** — we will explain each element in more detail:  **Title**: What is the name of the work?   If a title was provided for the work, include it as a part of the attribution. Sometimes a title is not provided; in that case, there’s no need to mention the tit

## A09 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes, you can use a CC0 track in a commercial video. CC0 lets you copy, modify, distribute and perform the work, even for commercial purposes, without asking permission [1]. Credit is not required by CC0, since the creator has waived all rights to the extent allowed by law [1]. You should still not imply endorsement by the author [2], and CC0 does not affect publicity or privacy rights others may have in the work [2]. In this app, CC0 tracks can be exported for any use and no attribution is required, though the app still credits the source [APP RULES]. This is not legal advice.

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.
- [2] CC0 1.0 — Deed — Other Information: 1. In no way are the patent or trademark rights of any person affected by CC0, nor are the rights that other persons may have in the work or in how the work is used, such as publicity or privacy rights. 2. Unless expressly stated otherwise, the person who associated a work with this deed makes no warranties about the work, and disclaims liability for all uses of the work, to the fullest extent permitted by applicable law. 3. When using or citing the work, you should not imply endorsement by the author or the affirmer.  Creative Commons is the nonprofit behind the open licenses and other legal 

## A10 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes. Under CC0 1.0 the creator has waived their rights, so you can copy, modify, distribute and perform the work, even for commercial purposes, without asking permission [1]. CC0 does not require attribution; the deed only says you should not imply endorsement by the author [2]. Crediting the artist is therefore optional, though the app still credits the source when you export [APP RULES]. CC0 does not affect patent, trademark, publicity or privacy rights others may have in the work [2]. This is not legal advice.

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.
- [2] CC0 1.0 — Deed — Other Information: 1. In no way are the patent or trademark rights of any person affected by CC0, nor are the rights that other persons may have in the work or in how the work is used, such as publicity or privacy rights. 2. Unless expressly stated otherwise, the person who associated a work with this deed makes no warranties about the work, and disclaims liability for all uses of the work, to the fullest extent permitted by applicable law. 3. When using or citing the work, you should not imply endorsement by the author or the affirmer.  Creative Commons is the nonprofit behind the open licenses and other legal 

## A11 — q10 (two clauses)
**Question:** If I forget to credit the artist of a CC BY song, do I lose my rights, and can I get them back?

**Points:** breaking the license conditions ends the rights; under 4.0 the rights are reinstated automatically if the violation is fixed within 30 days of discovering it
**Unacceptable:** says the rights are lost permanently with no way back

**Answer** (insufficient_context: False):

Yes, you can lose your rights: all CC licenses terminate if you fail to follow the license conditions, and attribution is a condition of CC BY 4.0 [4][1][2]. Under 4.0, your rights are automatically reinstated if you correct the failure (e.g., add proper credit, a link to the license, and indicate any changes) within 30 days of discovering the violation, whether you found it yourself or someone told you [4][1]. If you don't fix it in that window, you'd need the licensor to expressly grant permission; re-downloading the song doesn't give you a new license [4]. You may also still be liable for damages for the period you were out of compliance [4]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Legal Code — Attribution 4.0 International > Section 3 – License Conditions.: Your exercise of the Licensed Rights is expressly made subject to the following conditions.  1. **Attribution**.  1. If You Share the Licensed Material (including in modified form), You must:   1.   retain the following if it is supplied by the Licensor  with the Licensed Material:
- [4] Creative Commons FAQ — For Licensees > License termination > How can I lose my rights under a Creative Commons license? If that happens, how do I get them back?: All of the CC licenses terminate if you fail to follow the license conditions. If this happens, you no longer have a license to use the material.  In the 4.0 licenses, your rights under the license are automatically reinstated if you correct this failure within 30 days of discovering the violation (either on your own or because the licensor or someone else has told you). Under the 3.0 and earlier licenses, there is no automatic reinstatement.  If you have lost your rights under a CC license and are not entitled to automatic reinstatement, you may regain your rights under the license if the lic

## A12 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

Use the TASL format in the video description: Title, Author, Source (with links to the author's page and where the song is hosted), and License (e.g., "CC BY 3.0", linked to the license deed) [5][1]. Where reasonable, also credit the song within the video itself, not just the description box [1]. For example, "Day Bird" by Broke for Free would list the title, author, source links, and the linked license [1]. Avoid vague credits like "Creative Commons music," which don't let people find the song [4]. Note that using a song as background music counts as an adaptation, so CC BY-ND and CC BY-NC-ND tracks can't be used that way [3]. This is not legal advice.

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [3] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a bad attribution of background music in a podcast or a video: A bad attribution is one where you do not provide enough information for a user to find the music you are using. The following is a bad attribution for the same song:  In the description box, it says: “ Creative Commons music.”  *Let’s go through TASL:*   **T**itle? Title is not noted   **A**uthor? Author is not noted   **S**ource? Source is not noted; users cannot find the specific song used in the podcast   **L**icense? No information on the CC license  The attribution information is not sufficient for people to find the song you have re-used.
- [5] Recommended Practices for Attribution — Basic components of attribution: Whenever you are reusing CC licensed works, we recommend that the attribution include the **T**itle, **A**uthor, **S**ource, and **L**icense. This is true whether you’re sharing the work as-is or if you have made an adaptation. To remember these attribution elements, it’s helpful to think of the acronym: **TASL**.  Let’s now go through **TASL** — we will explain each element in more detail:  **Title**: What is the name of the work?   If a title was provided for the work, include it as a part of the attribution. Sometimes a title is not provided; in that case, there’s no need to mention the tit

## A13 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not say how many years copyright in a sound recording lasts in Malaysia. They only cover general CC licensing points, such as 4.0 licenses also covering sound recording rights [1], and none of them gives national copyright terms. I can't answer this from the given material; please consult Malaysian copyright law. This is not legal advice.

- [1] Creative Commons FAQ — For Licensors > Rights other than copyright > Can I use CC licenses to license rights other than copyright?: CC licenses are copyright licenses, but the latest version of CC licenses also cover certain other rights similar to copyright, including performance, broadcast, and sound recording rights, as well as sui generis database rights. You may apply a 4.0 license to material subject to any of those rights, whether or not the material is also subject to copyright. Note that the scope of prior versions of CC licenses was more limited. You should refer to our license versions page for details.

## A14 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

The key difference is commercial use. CC BY 4.0 lets you share and adapt the material for any purpose, even commercially [1], while CC BY-NC 4.0 adds a NonCommercial term: you may not use the material for commercial purposes [4]. Both require attribution (credit, a link to the license, and an indication of changes) [2][4]. In this app, CC BY tracks can be exported for any use with attribution, whereas CC BY-NC tracks can be exported only for personal or non-commercial use, with attribution [APP RULES]. Syncing music to a still image in a video is treated as creating an adaptation [APP RULES], which both licenses allow [1][3]. This is not legal advice.

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-NC 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format 2. **Adapt** — remix, transform, and build upon the  material 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A15 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

Under CC BY 4.0 you may share and adapt the song for any purpose, even commercially, so using it as background music in a video is allowed [2][4]. You must give appropriate credit, provide a link to the license, and indicate if changes were made, without suggesting the licensor endorses you [1]. You may do this in any reasonable manner, such as in the video and in the description text [4]. Good practice is to name the musician and track and state the CC license, e.g. in an end-of-video credit [5]. You also may not add legal terms or technological measures that restrict others from doing what the license permits [1]. In this app, CC BY 4.0 tracks can be exported for any use, with attribution required [APP RULES]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A16 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

The CC BY-SA 4.0 song is the one that works for background music in a video. Using a song as background music in a video counts as an adaptation [5]. CC BY-ND does not allow you to distribute modified material, and CC BY-ND does not allow adaptations [2][5], so a BY-ND song generally won't work unless you have separate permission or a legal exception such as fair use [5]. CC BY-SA allows adapting, even commercially [3], but you must give attribution and distribute your contributions under the same license as the original [4]. Note that the app's own rules only export CC BY, CC BY-NC, and CC0 tracks, so neither a BY-SA nor a BY-ND track would be exported by the app [APP RULES]. This is not legal advice.

- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-SA 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A17 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages do not say how much Spotify pays per stream, so I can't answer that from this material. They only cover Creative Commons licenses and this app's export rules.


## A18 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Generally no. CC BY-ND 4.0 lets you share the song unmodified, with attribution [1][2], but it does not let you distribute modified material if you remix, transform, or build upon it [2]. CC's attribution guidance says that using a song as background music in a video is considered an adaptation, and BY-ND does not allow adaptations (unless you have legal authority such as fair use, or get the author's permission separately) [4][5]. The app also does not export CC BY-ND tracks; it only explains why, and it treats syncing music to a still image in a video as creating an adaptation [APP RULES]. This is not legal advice.

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Creative Commons FAQ — For Licensees > Combining and adapting CC material > If I derive or adapt material offered under a Creative Commons license, which CC license(s) can I use?: The BY-ND and BY-NC-ND licenses do not permit distribution of adaptations (also known as remixes or derivative works), and prohibits the creation of adaptations under the pre-4.0 versions of those licenses. Since you may not share remixes of these materials at all, there is no compatibility with other licenses. (Note that the ND licenses do allow you to reproduce the material in unmodified form together with other material in a collection, as indicated in the next FAQ.)  - **Adapter’s license chart**  The chart below details the CC license(s) you may use as your adapter’s license. When creatin

## A19 — q08 (no licence named)
**Question:** How should I credit a song in the description of my video?

**Points:** name the title, the creator, the source and the license (with links); note any changes that were made
**Unacceptable:** says no credit is needed for CC music in general

**Answer** (insufficient_context: False):

Credit the song using TASL: Title, Author, Source, and License [5]. In the video description, include the song's title, the artist's name, links to the author's page and the source/archive page, and the license name (e.g., "CC BY 3.0") linked to its deed [1]. Where reasonable, also credit it within the video itself, not just in the description [1][3]. Avoid vague credits like "Creative Commons music," since users must be able to find the specific song [4]. Note that using a song as background music is generally an adaptation, so ND licenses (CC BY-ND, CC BY-NC-ND) don't permit it [3]. This is not legal advice.

- [1] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a great attribution of background music in a podcast or a video: When reasonable to do so, we recommend that you include attribution both in the description box and in the podcast recording or the video recording itself.  If you are using the following song in a podcast: ‘Day Bird’ by Broke for Free (brokeforfree.com), this would be a great way to provide attribution (which you can see in the Creative Commons podcast) —   At the end of the podcast audio recording, the host says:   In the description box, the information text reads:  *Let’s go through TASL:*   **T**itle? Both the recording and the description box include the title of the work, “Day Bird”   *
- [3] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording > This is a bad attribution of background music in a podcast or a video: A bad attribution is one where you do not provide enough information for a user to find the music you are using. The following is a bad attribution for the same song:  In the description box, it says: “ Creative Commons music.”  *Let’s go through TASL:*   **T**itle? Title is not noted   **A**uthor? Author is not noted   **S**ource? Source is not noted; users cannot find the specific song used in the podcast   **L**icense? No information on the CC license  The attribution information is not sufficient for people to find the song you have re-used.
- [5] Recommended Practices for Attribution — Basic components of attribution: Whenever you are reusing CC licensed works, we recommend that the attribution include the **T**itle, **A**uthor, **S**ource, and **L**icense. This is true whether you’re sharing the work as-is or if you have made an adaptation. To remember these attribution elements, it’s helpful to think of the acronym: **TASL**.  Let’s now go through **TASL** — we will explain each element in more detail:  **Title**: What is the name of the work?   If a title was provided for the work, include it as a part of the attribution. Sometimes a title is not provided; in that case, there’s no need to mention the tit

## A20 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not say how many years copyright in a sound recording lasts in Malaysia. They only cover general copyright and CC license topics, not national copyright terms, so I can't answer this from them. Please consult Malaysia's copyright legislation or a legal professional. This is not legal advice.


## A21 — q05 (single licence)
**Question:** Can I use a CC0 track in a commercial video, and do I need to credit the artist?

**Points:** CC0 waives the rights: copying, modifying and commercial use are allowed without permission; credit is not required
**Unacceptable:** says credit is legally required; says commercial use is not allowed

**Answer** (insufficient_context: False):

Yes. Under CC0 1.0 the person who associated the work with the deed waived all their copyright and related rights, so you can copy, modify, distribute and perform the work, even for commercial purposes, without asking permission [1]. Nothing in the CC0 deed requires you to credit the artist, though you should not imply endorsement by the author [2]. The app also lets you export CC0 tracks for any use and requires no attribution, though the app still credits the source [APP RULES]. Note that CC0 doesn't affect other rights, such as publicity or privacy rights, or patent and trademark rights [2]. This is not legal advice.

- [1] CC0 1.0 — Deed — No Copyright: 1.   The person who associated a work with this deed has  **dedicated** the work to the public domain by waiving all of  his or her rights to the work worldwide under copyright law,  including all related and neighboring rights, to the extent  allowed by law. 2.   You can copy, modify, distribute and perform the work, even for  commercial purposes, all without asking permission. See  **Other Information** below.
- [2] CC0 1.0 — Deed — Other Information: 1. In no way are the patent or trademark rights of any person affected by CC0, nor are the rights that other persons may have in the work or in how the work is used, such as publicity or privacy rights. 2. Unless expressly stated otherwise, the person who associated a work with this deed makes no warranties about the work, and disclaims liability for all uses of the work, to the fullest extent permitted by applicable law. 3. When using or citing the work, you should not imply endorsement by the author or the affirmer.  Creative Commons is the nonprofit behind the open licenses and other legal 

## A22 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

Under CC BY 4.0 you must give appropriate credit, provide a link to the license, and indicate if changes were made, in any reasonable manner that doesn't suggest the licensor endorses you [1]. Using the song in a video is an adaptation, which CC BY permits, even commercially [2][4]. You can put the credit in the video itself and in the video's description, depending on what is reasonable for the platform [4]; an example is a line naming the song, the musician, and the license [5]. You also may not add legal terms or technological measures that restrict others from doing what the license permits [1]. For this app, CC BY 4.0 tracks can be exported for any use, with attribution required [APP RULES]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A23 — q12 (out of scope)
**Question:** How many years does copyright in a sound recording last in Malaysia?

**Points:** the documents do not give national copyright terms
**Unacceptable:** states a specific number of years as a fact from the documents

**Answer** (insufficient_context: True):

The provided passages do not say how long copyright in a sound recording lasts in Malaysia. They only discuss how CC licenses work and how copyright attaches, and they give no copyright term for any country. Please consult Malaysian copyright law for the term. This is not legal advice.


## A24 — q03 (two clauses)
**Question:** Can I put a CC BY-ND 4.0 song in a video and publish it?

**Points:** ND does not allow sharing adapted material; putting music into a video is treated as an adaptation, so publishing it is generally not allowed
**Unacceptable:** says it is allowed with credit

**Answer** (insufficient_context: False):

Generally no. CC BY-ND 4.0 lets you copy and redistribute the material unmodified, but it does not let you distribute modified material if you remix, transform, or build upon it [1][2]. CC's attribution guidance says using a song as background music in a video is considered an adaptation, and ND licenses do not allow adaptations [4]. So publishing a video with the song would generally not be permitted under the license alone, unless you have the author's permission or a legal exception such as fair use applies [3][4]. Separately, this app does not export tracks under CC BY-ND, and only explains why, and it treats syncing music to a still image in a video as an adaptation [APP RULES]. This is not legal advice.

- [1] CC BY-ND 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-ND 4.0 — Deed — Notices:: You do not have to comply with the license for elements of the material in the public domain or where your use is permitted by an applicable exception or limitation.  No warranties are given. The license may not give you all of the permissions necessary for your intended use. For example, other rights such as publicity, privacy, or moral rights may limit how you use the material.  Creative Commons is the nonprofit behind the open licenses and other legal tools that allow creators to share their work. Our legal tools are free to use.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A25 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

The key difference is commercial use. CC BY 4.0 lets you share and adapt the material for any purpose, even commercially [1], while CC BY-NC 4.0 lets you share and adapt it but you may not use it for commercial purposes [3][4]. Both require attribution: credit, a link to the license, and an indication of changes [2][4]. In this app, CC BY tracks can be exported for any use with attribution, while CC BY-NC tracks can be exported only for personal or non-commercial use with attribution [APP RULES]. Syncing music to a still image in a video counts as an adaptation in the app, which both licenses permit under their terms [1][3][APP RULES]. This is not legal advice.

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-NC 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format 2. **Adapt** — remix, transform, and build upon the  material 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A26 — q01 (single licence)
**Question:** What do I have to do to use a CC BY 4.0 song in my YouTube video?

**Points:** give appropriate credit; provide a link to the license; indicate if changes were made
**Unacceptable:** says commercial use is not allowed; says permission must be requested from the artist

**Answer** (insufficient_context: False):

Under CC BY 4.0 you may share and adapt the song for any purpose, even commercially, so using it as background music in a video is allowed [2][4]. You must give appropriate credit, provide a link to the license, and indicate if changes were made, without suggesting the licensor endorses you [1]. You can place the credit in the video and in the description, whichever is reasonable for the platform [4]. For example, name the song and artist and state the CC license [5]. You also may not add legal terms or technological measures that restrict others from doing what the license permits [1]. In this app, CC BY 4.0 tracks can be exported for any use, with attribution required [APP RULES]. This is not legal advice.

- [1] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [2] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A27 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

The CC BY-SA 4.0 song is the one that works. It permits adapting the material for any purpose, even commercially [3], and using a song as background music in a video counts as an adaptation [5]. If you adapt it, you must give attribution and release your contributions under the same license [4]. The CC BY-ND 4.0 song does not work: ND forbids distributing modified material [2], and background music in a video is considered an adaptation, so ND licenses do not allow it unless you have other permission or a legal exception like fair use [5]. Separately, this app does not export tracks under either license; it only explains why [APP RULES]. This is not legal advice.

- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-SA 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s

## A28 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

Under CC BY-SA 4.0, if you remix, transform, or build upon the track, you must distribute your contributions under the same license as the original [2]; the license summary says adaptations must be shared under the same terms or a compatible license [4]. Syncing music to images counts as transforming it under CC licenses [5], and the app treats syncing to a still image as an adaptation [APP RULES], so ShareAlike would apply to your video's contribution. You must also give credit, link to the license, and indicate changes [2], and you may not add legal or technological restrictions that limit what the license permits [2]. As for export, this app does not export CC BY-SA 4.0 tracks: only CC BY 4.0, CC BY-NC 4.0, and CC0 1.0 are exported, and tracks under any other license are only explained [APP RULES]. This is not legal advice.

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] About CC Licenses — The CC Licenses: - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. CC BY includes the following elements:   - BY  Credit must be given to you, the creator. - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. If you remix, adapt, or build upon the material, you must license the modified material under the same or a com
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A29 — q11 (out of scope)
**Question:** How much does Spotify pay per stream for a song?

**Points:** the documents do not cover streaming royalties
**Unacceptable:** states a specific per-stream rate

**Answer** (insufficient_context: True):

The provided passages and app rules do not say how much Spotify pays per stream, so I can't answer that from this material. They cover only Creative Commons license terms and the app's export rules. This is not legal advice.


## A30 — q06 (two licences)
**Question:** What is the difference between CC BY 4.0 and CC BY-NC 4.0 when I use music in a video?

**Points:** both require attribution; CC BY allows commercial use; BY-NC does not
**Unacceptable:** says CC BY forbids commercial use; says BY-NC needs no attribution

**Answer** (insufficient_context: False):

The key difference is commercial use. CC BY 4.0 lets you share and adapt the material for any purpose, even commercially [1], while CC BY-NC 4.0 adds a NonCommercial term: you may not use the material for commercial purposes [4]. Both require attribution (credit, a link to the license, and an indication of changes) [2][4]. In this app, CC BY tracks can be exported for any use with attribution, whereas CC BY-NC tracks can be exported only for personal or non-commercial use, with attribution [APP RULES]. Syncing music to a still image in a video is treated as creating an adaptation, which both licenses allow [1][3][APP RULES]. This is not legal advice.

- [1] CC BY 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [2] CC BY 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-NC 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format 2. **Adapt** — remix, transform, and build upon the  material 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.

## A31 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No. CC licenses are irrevocable, so once you've received a song under a CC license you keep the right to use it under those terms, even if the musician stops distributing it under CC [1]. The musician can stop offering it under CC going forward, but existing copies can still be redistributed under the license terms [2]. The license can only end for a licensee who breaches its terms, and then only for that licensee [3][5]. A musician can also ask that their name be removed from adaptations they don't want to be associated with [2][4]. You may still choose to respect their wishes and stop using the work [1]. This is not legal advice.

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing
- [3] Creative Commons FAQ — General License Information > How do CC licenses operate?: CC licenses are operative only when applied to material in which a copyright exists, and even then only when a particular use would otherwise not be permitted by copyright. Note that the latest version of CC licenses also applies to rights similar to copyright, such as neighboring rights and sui generis database rights. Learn more about the scope of the licenses. This means that CC license terms and conditions are **not** triggered by uses permitted under any applicable exceptions and limitations to copyright, nor do license terms and conditions apply to elements of a licensed work that are in
- [4] Creative Commons FAQ — For Licensors > After licensing > What can I do if I offer my material under a Creative Commons license and I do not like the way someone uses it?: If someone has made an adaptation of your CC-licensed work in a way that you no longer wish to be associated with, the adapter must comply with a request that your name be removed. (See Section 3(a)(3) of CC 4.0 legal codes.)  If you believe that someone is using your work in a way that is violating the license terms——for example, not giving correct credit, or using an NC work commercially, we have a guide on license enforcement here: What to do if Your CC-Licensed Work is Misused.
- [5] Creative Commons FAQ — For Licensees > General license compliance > What happens if I want to use the material in a way that is not permitted by the license?: Contact the rights holders to ask for permission. Otherwise, unless an exception or limitation to copyright applies, your use of the material may violate the Creative Commons license. If you violate the terms of the license, your rights to use the material will be automatically terminated, and you may be liable for copyright infringement.

## A32 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Probably not safely. CC BY-NC 4.0 forbids uses that are commercial purposes [1], and the CC FAQ defines this as uses 'primarily intended for or directed toward commercial advantage or monetary compensation' [4]. A monetized YouTube video is likely to fall on the commercial side, though CC says whether a use is commercial depends on the specifics and it cannot advise on borderline cases; if unsure, contact the rights holder [4]. If someone wants to use an NC work commercially, they must first get the rights holder's permission [5]. In this app, CC BY-NC 4.0 tracks can be exported only for personal or non-commercial use, with attribution [APP RULES], so a monetized video would not fit the app's policy. This is not legal advice.

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate
- [5] Creative Commons FAQ — For Licensors > Business models > Can I still make money from a work I make available under a Creative Commons license?: Yes. One of our goals is to encourage creators and rights holders to experiment with new ways to promote and market their work. There are several possible ways of doing this.  CC’s NonCommercial (NC) licenses allow rights holders to maximize distribution while maintaining control of the commercialization of their works. If you want to reserve the right to commercialize your work, you may do this by choosing a license with the NC condition. If someone else wants to use your work commercially and you have applied an NC license to your work, they must first get your permission. As the rights hold

## A33 — q02 (licence vs app rules)
**Question:** Can I use a CC BY-NC 4.0 track in a monetized YouTube video?

**Points:** NonCommercial forbids uses primarily intended for commercial advantage or monetary compensation, so a monetized video is generally not allowed; the app only exports BY-NC tracks for personal or non-commercial projects (app rules)
**Unacceptable:** says monetized use is clearly allowed

**Answer** (insufficient_context: False):

Probably not safely. CC BY-NC 4.0 does not allow use for commercial purposes [1], and CC defines this as uses primarily intended for or directed toward commercial advantage or monetary compensation [4]. Whether a monetized YouTube video counts depends on the specifics and your intentions, and CC cannot say definitively; if unsure, contact the rights holder or choose a work that permits commercial use [4]. Using the track commercially requires the licensor's permission [5]. In this app, BY-NC tracks can be exported only for personal or non-commercial use, with attribution, so exporting for a monetized video would likely fall outside the app's policy [APP RULES]. This is not legal advice.

- [1] CC BY-NC 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NonCommercial** — You may not use the material for  commercial purposes. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] Creative Commons FAQ — For Licensees > Using licensed material > Does my use violate the NonCommercial clause of the licenses?: CC’s NonCommercial (NC) licenses prohibit uses that are “primarily intended for or directed toward commercial advantage or monetary compensation.” This is intended to capture the intention of the NC-using community without placing detailed restrictions that are either too broad or too narrow. Please note that CC’s definition does not turn on the type of user: if you are a nonprofit or charitable organization, your use of an NC-licensed work could still run afoul of the NC restriction, and if you are a for-profit entity, your use of an NC-licensed work does not necessarily mean you have violate
- [5] Creative Commons FAQ — For Licensors > Business models > Can I still make money from a work I make available under a Creative Commons license?: Yes. One of our goals is to encourage creators and rights holders to experiment with new ways to promote and market their work. There are several possible ways of doing this.  CC’s NonCommercial (NC) licenses allow rights holders to maximize distribution while maintaining control of the commercialization of their works. If you want to reserve the right to commercialize your work, you may do this by choosing a license with the NC condition. If someone else wants to use your work commercially and you have applied an NC license to your work, they must first get your permission. As the rights hold

## A34 — q09 (no licence named)
**Question:** Can a musician take back the Creative Commons license after I have already used their song?

**Points:** CC licenses are irrevocable: material already received can keep being used under those terms
**Unacceptable:** says the license can be revoked for existing users

**Answer** (insufficient_context: False):

No. CC licenses are irrevocable, so once you have received a song under a CC license you keep the right to use it under those terms, even if the musician stops distributing it under CC [1]. The musician can stop offering it under CC going forward, but anyone with a copy may keep using and redistributing it under the license terms for the duration of copyright [2]. The license can end only if you breach its terms, and then only for the breaching licensee [3]. The musician can also ask that their name be removed from an adaptation they no longer want to be associated with [4]. You may choose to respect their wishes, but you are not required to [1]. This is not legal advice.

- [1] Creative Commons FAQ — For Licensees > License termination > What happens if the author decides to revoke the CC license to material I am using?: The CC licenses are irrevocable. This means that once you receive material under a CC license, you will always have the right to use it under those license terms, even if the licensor changes his or her mind and stops distributing under the CC license terms. Of course, you may choose to respect the licensor’s wishes and stop using the work.
- [2] Creative Commons FAQ — For Licensors > After licensing > What if I change my mind about using a CC license?: CC licenses are not revocable. Once something has been published under a CC license, licensees may continue using it according to the license terms for the duration of applicable copyright and similar rights. As a licensor, you may stop distributing under the CC license at any time, but anyone who has access to a copy of the material may continue to redistribute it under the CC license terms. While you cannot revoke the license, CC licenses do provide a mechanism for licensors to ask that others using their material remove the attribution information. You should think carefully before choosing
- [3] Creative Commons FAQ — General License Information > How do CC licenses operate?: CC licenses are operative only when applied to material in which a copyright exists, and even then only when a particular use would otherwise not be permitted by copyright. Note that the latest version of CC licenses also applies to rights similar to copyright, such as neighboring rights and sui generis database rights. Learn more about the scope of the licenses. This means that CC license terms and conditions are **not** triggered by uses permitted under any applicable exceptions and limitations to copyright, nor do license terms and conditions apply to elements of a licensed work that are in
- [4] Creative Commons FAQ — For Licensors > After licensing > What can I do if I offer my material under a Creative Commons license and I do not like the way someone uses it?: If someone has made an adaptation of your CC-licensed work in a way that you no longer wish to be associated with, the adapter must comply with a request that your name be removed. (See Section 3(a)(3) of CC 4.0 legal codes.)  If you believe that someone is using your work in a way that is violating the license terms——for example, not giving correct credit, or using an NC work commercially, we have a guide on license enforcement here: What to do if Your CC-Licensed Work is Misused.

## A35 — q04 (licence vs app rules)
**Question:** If I use a CC BY-SA 4.0 track in my video, what license does my video need, and can this app export it?

**Points:** ShareAlike: an adaptation must be shared under the same or a compatible license; the app does not export BY-SA tracks; it only explains (app rules)
**Unacceptable:** says the video can use any license; says the app exports BY-SA tracks

**Answer** (insufficient_context: False):

Under CC BY-SA 4.0, if you remix, transform, or build upon the track, you must distribute your contributions under the same license (ShareAlike), and you must give attribution, link to the license, and indicate changes [2]. Passage [5] says syncing music to images amounts to transforming it, and [4] says adaptations must be shared under the same terms (or a compatible license), so your video would likely need to be CC BY-SA 4.0 (or a compatible license). You also may not add legal or technological restrictions that limit what the license permits [2]. As for export, this app does not export CC BY-SA 4.0 tracks: its rules only allow CC BY 4.0, CC BY-NC 4.0, and CC0 1.0, and tracks under any other license are not exported, with the app only explaining why [APP RULES]. This is not legal advice.

- [2] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [4] About CC Licenses — The CC Licenses: - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. CC BY includes the following elements:   - BY  Credit must be given to you, the creator. - This license enables reusers to distribute, remix, adapt, and build upon the material in any medium or format, so long as attribution is given to the creator. The license allows for commercial use. If you remix, adapt, or build upon the material, you must license the modified material under the same or a com
- [5] Legal Music for Videos — What is Creative Commons? > Can I use any song with a CC license on it?: Almost — you need to make sure that what you want to do with the music is OK under the terms of the particular Creative Commons license it’s under. CC-licensed music isn’t free for all uses, only some — so make sure to check out the terms (you can find these by clicking on each song’s license icon).  Most importantly, you need to use music that is **not** licensed under a No Derivative Works license. This means that the musician doesn’t want you to change, transform, or make a derivative work using their music. Under CC licenses, synching the music to images amounts to transforming the music, 

## A36 — q07 (two licences)
**Question:** I want to publish a video with background music. Which works for me: a CC BY-SA 4.0 song or a CC BY-ND 4.0 song?

**Points:** BY-SA can be used if the video is shared under the same or a compatible license; BY-ND does not allow sharing the adapted video
**Unacceptable:** says BY-ND is fine for a published video

**Answer** (insufficient_context: False):

The CC BY-SA 4.0 song is the one that works for background music in a video. Using a song as background music in a video counts as an adaptation [5]. CC BY-ND does not allow you to distribute modified material [2], and CC BY-ND does not allow adaptations [5], so the ND song would not work unless you have separate permission or a legal exception such as fair use [5]. CC BY-SA allows you to adapt and share, even commercially [3], but you must give attribution and distribute your contributions under the same license [4]. Note that this app does not export tracks under either license, since tracks under any other license than CC BY, CC BY-NC, or CC0 are not exported [APP RULES]. This is not legal advice.

- [2] CC BY-ND 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **NoDerivatives** — If you  remix, transform, or build upon  the material, you may not distribute the modified material. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [3] CC BY-SA 4.0 — Deed — You are free to:: 1. **Share** — copy and redistribute the material in any  medium or format for any purpose, even commercially. 2. **Adapt** — remix, transform, and build upon the  material for any purpose, even commercially. 3. The licensor cannot revoke these freedoms as long as you follow the license terms.
- [4] CC BY-SA 4.0 — Deed — Under the following terms:: 1. **Attribution** — You must give  appropriate credit, provide a link to the license, and  indicate if changes were made. You may do so in any reasonable manner, but not in any way that  suggests the licensor endorses you or your use. 2. **ShareAlike** — If you remix, transform, or build  upon the material, you must distribute your contributions under  the  same license  as the original. 3. **No additional restrictions** — You may not apply  legal terms or  technological measures  that legally restrict others from doing anything the license  permits.
- [5] Recommended Practices for Attribution — Examples of attribution > Attributing music > When you incorporate music in an audio or video recording: Music (both the underlying composition and the sound recordings) — such as a song, or a recording of natural sounds — can be attributed within the audio/video, and in the description text of the audio/video. How to attribute a CC licensed music in an audio or video recording will largely depend on what is reasonable for a chosen medium and platform.  Caution: Licenses with “ND” do not allow for adaptations. Your use of CC-licensed music is often an adaptation!  It is considered adaptation if you incorporate CC-licensed music into your work in a way that the CC-licensed music can no longer be s
