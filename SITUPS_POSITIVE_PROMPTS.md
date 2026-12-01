# Sit-ups: official H3 reference prompt format

Project: **Sit-ups - positive camera prompts - FL2VA patch PDD-ACC** (`40c251d5-ea99-4d5b-af5c-5cd054ba3db7`).

Uses REF2VA conditioning on the FL2VA + REF2VA-patch model path: six reference fields, explicit shot markers,
350–500-word detailed descriptions, shot-specific retention, and positive descriptions.
The base-mode first/last-frame alignment instruction is reserved for actual FL2VA frame conditioning.

Sources:

- https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt
- https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt

## Segment 01 - Establish sit-ups

```text
subject_definitions:
<Subject 1> is the person in <Picture 1>. Their facial features, hairstyle, skin tone, body proportions and dark shorts match the reference image.

summary:
[reference generation] The target video shows <Subject 1>, whose appearance follows <Picture 1>, performing controlled sit-ups on a dark mat in a softly lit exercise room. The camera establishes a frontal view.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - The referenced facial identity, dark hairstyle, skin tone, physique and dark shorts remain consistent throughout the shots.

detailed_description:
The target video has a naturalistic live-action style with soft, even indoor lighting and clear exercise movement in a simple room.

[Shot 1] The camera holds a static medium-wide frontal shot from the foot of the mat, slightly above knee height. <Subject 1> lies along the center of the mat with bent knees, planted feet and arms crossed over the chest. Their head, torso, knees and feet fit comfortably inside the composition throughout each repetition. They raise their shoulders and torso toward their thighs, pause briefly, then lower their back onto the mat. Their chest and face point toward the camera during each rise. The steady exercise rhythm continues through the final moment. Gentle exhalations accompany each rise, with soft fabric rustles and mat contact during each descent.

The person has the facial features, dark hairstyle, skin tone, physique and dark exercise shorts defined by <Subject 1> in the reference image. The shorts sit naturally at the waist and form small folds around the hips as the torso moves. Soft room light reveals the face, shoulders and abdomen with gentle shading. The dark mat remains flat against the beige floor, with its long edges aligned with the person's body. The pale wall and floor establish a simple exercise-room setting. Each repetition begins with the back approaching the mat, the knees comfortably bent and the soles supported by the mat. The shoulders lift first, followed by the upper back, as the torso rises toward the thighs. The hips remain supported throughout the rise. The crossed forearms move with the chest and stay close to the body. A brief upright phase flows into a controlled descent, with the back and shoulders progressively returning toward the mat. The next repetition follows at the same moderate exercise pace. The head follows the torso naturally, and the gaze follows the direction of the face. The feet retain their planted positions while the upper body performs the exercise. The movement remains active through the closing moment of the shot. An audible exhalation accompanies the effort of each rise. A softer inhalation accompanies the lowering movement. Short fabric rustles follow the motion of the shorts and crossed arms, and gentle padded contact marks the shoulders returning toward the mat. Low indoor room tone supports these close physical sounds throughout the exercise.

overall_soundscape:
Quiet indoor room tone, rhythmic exertion breathing, soft clothing rustles and gentle exercise-mat contact.

non_diegetic_music:
N/A
```

## Segment 02 - Stationary continuation

```text
subject_definitions:
<Subject 1> is the person in <Picture 1>. Their facial features, hairstyle, skin tone, body proportions and dark shorts match the reference image.

summary:
[video continuation + reference generation] The target video shows <Subject 1>, whose appearance follows <Picture 1>, performing controlled sit-ups on a dark mat in a softly lit exercise room. The established frontal view and exercise rhythm continue.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - The referenced facial identity, dark hairstyle, skin tone, physique and dark shorts remain consistent throughout the shots.

detailed_description:
The target video has a naturalistic live-action style with soft, even indoor lighting and clear exercise movement in a simple room.

[Shot 1] The camera holds a static medium-wide frontal shot along the existing foot-to-head axis of the mat. <Subject 1> continues the established sit-up rhythm, raising the torso toward the bent knees and lowering onto the mat. Both feet stay planted, arms remain crossed over the chest, and the face turns toward the lens during each rise. The full head, torso, knees and feet remain comfortably inside the composition. The pale wall, beige floor and mat stay in their established screen positions. Steady breathing, clothing rustles and soft mat contact follow each repetition.

The person has the facial features, dark hairstyle, skin tone, physique and dark exercise shorts defined by <Subject 1> in the reference image. The shorts sit naturally at the waist and form small folds around the hips as the torso moves. Soft room light reveals the face, shoulders and abdomen with gentle shading. The dark mat remains flat against the beige floor, with its long edges aligned with the person's body. The pale wall and floor establish a simple exercise-room setting. Each repetition begins with the back approaching the mat, the knees comfortably bent and the soles supported by the mat. The shoulders lift first, followed by the upper back, as the torso rises toward the thighs. The hips remain supported throughout the rise. The crossed forearms move with the chest and stay close to the body. A brief upright phase flows into a controlled descent, with the back and shoulders progressively returning toward the mat. The next repetition follows at the same moderate exercise pace. The head follows the torso naturally, and the gaze follows the direction of the face. The feet retain their planted positions while the upper body performs the exercise. The movement remains active through the closing moment of the shot. An audible exhalation accompanies the effort of each rise. A softer inhalation accompanies the lowering movement. Short fabric rustles follow the motion of the shorts and crossed arms, and gentle padded contact marks the shoulders returning toward the mat. Low indoor room tone supports these close physical sounds throughout the exercise.

overall_soundscape:
Quiet indoor room tone, rhythmic exertion breathing, soft clothing rustles and gentle exercise-mat contact.

non_diegetic_music:
N/A
```

## Segment 03 - Slow push-in

```text
subject_definitions:
<Subject 1> is the person in <Picture 1>. Their facial features, hairstyle, skin tone, body proportions and dark shorts match the reference image.

summary:
[video continuation + reference generation] The target video shows <Subject 1>, whose appearance follows <Picture 1>, performing controlled sit-ups on a dark mat in a softly lit exercise room. The camera gradually pushes in from the established frontal view toward the face and upper chest.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - The referenced facial identity, dark hairstyle, skin tone, physique and dark shorts remain consistent throughout the shots.

detailed_description:
The target video has a naturalistic live-action style with soft, even indoor lighting and clear exercise movement in a simple room.

[Shot 1] The camera pushes in with large amplitude at slow speed toward <Subject 1>'s face and upper chest. Beginning in the established frontal view, the camera travels forward along the foot-to-head axis of the mat throughout this single continuous shot. The framing progressively tightens until the face, shoulders and upper chest fill the frame, with comfortable space above the head during each rise. <Subject 1> keeps performing sit-ups at the established rhythm, arms crossed and face directed toward the lens during each rise. The pale wall and floor expand toward the frame edges as the camera approaches. Rhythmic breathing and soft fabric rustles accompany the movement.

The person has the facial features, dark hairstyle, skin tone, physique and dark exercise shorts defined by <Subject 1> in the reference image. The shorts sit naturally at the waist and form small folds around the hips as the torso moves. Soft room light reveals the face, shoulders and abdomen with gentle shading. The dark mat remains flat against the beige floor, with its long edges aligned with the person's body. The pale wall and floor establish a simple exercise-room setting. Each repetition begins with the back approaching the mat, the knees comfortably bent and the soles supported by the mat. The shoulders lift first, followed by the upper back, as the torso rises toward the thighs. The hips remain supported throughout the rise. The crossed forearms move with the chest and stay close to the body. A brief upright phase flows into a controlled descent, with the back and shoulders progressively returning toward the mat. The next repetition follows at the same moderate exercise pace. The head follows the torso naturally, and the gaze follows the direction of the face. The feet retain their planted positions while the upper body performs the exercise. The movement remains active through the closing moment of the shot. An audible exhalation accompanies the effort of each rise. A softer inhalation accompanies the lowering movement. Short fabric rustles follow the motion of the shorts and crossed arms, and gentle padded contact marks the shoulders returning toward the mat. Low indoor room tone supports these close physical sounds throughout the exercise.

overall_soundscape:
Quiet indoor room tone, rhythmic exertion breathing, soft clothing rustles and gentle exercise-mat contact.

non_diegetic_music:
N/A
```

## Segment 04 - Slow pull-out

```text
subject_definitions:
<Subject 1> is the person in <Picture 1>. Their facial features, hairstyle, skin tone, body proportions and dark shorts match the reference image.

summary:
[video continuation + reference generation] The target video shows <Subject 1>, whose appearance follows <Picture 1>, performing controlled sit-ups on a dark mat in a softly lit exercise room. The camera gradually pulls out from the established close view to a medium-wide frontal composition.

retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - The referenced facial identity, dark hairstyle, skin tone, physique and dark shorts remain consistent throughout the shots.

detailed_description:
The target video has a naturalistic live-action style with soft, even indoor lighting and clear exercise movement in a simple room.

[Shot 1] The camera pulls out with large amplitude at slow speed from <Subject 1>'s face and upper chest. Beginning with the established close framing, the camera travels backward along the head-to-foot axis of the mat throughout this single continuous shot. The framing steadily widens to reveal the torso, bent knees, planted feet and full exercise mat, ending in a medium-wide frontal view with space around the body. <Subject 1> continues the steady sit-up rhythm with arms crossed and face directed toward the lens during each rise. The widening view reveals more beige floor and pale wall. Breathing, fabric rustles and gentle mat contact continue with the exercise.

The person has the facial features, dark hairstyle, skin tone, physique and dark exercise shorts defined by <Subject 1> in the reference image. The shorts sit naturally at the waist and form small folds around the hips as the torso moves. Soft room light reveals the face, shoulders and abdomen with gentle shading. The dark mat remains flat against the beige floor, with its long edges aligned with the person's body. The pale wall and floor establish a simple exercise-room setting. Each repetition begins with the back approaching the mat, the knees comfortably bent and the soles supported by the mat. The shoulders lift first, followed by the upper back, as the torso rises toward the thighs. The hips remain supported throughout the rise. The crossed forearms move with the chest and stay close to the body. A brief upright phase flows into a controlled descent, with the back and shoulders progressively returning toward the mat. The next repetition follows at the same moderate exercise pace. The head follows the torso naturally, and the gaze follows the direction of the face. The feet retain their planted positions while the upper body performs the exercise. The movement remains active through the closing moment of the shot. An audible exhalation accompanies the effort of each rise. A softer inhalation accompanies the lowering movement. Short fabric rustles follow the motion of the shorts and crossed arms, and gentle padded contact marks the shoulders returning toward the mat. Low indoor room tone supports these close physical sounds throughout the exercise.

overall_soundscape:
Quiet indoor room tone, rhythmic exertion breathing, soft clothing rustles and gentle exercise-mat contact.

non_diegetic_music:
N/A
```

## Segment 05 - Side-profile cut

```text
subject_definitions:
<Subject 1> is the person in <Picture 1>. Their facial features, hairstyle, skin tone, body proportions and dark shorts match the reference image.

summary:
[video continuation + reference generation] The target video shows <Subject 1>, whose appearance follows <Picture 1>, performing controlled sit-ups on a dark mat in a softly lit exercise room. The established exercise continues through a cut to a left-side profile view.

retention_analysis:
<Subject 1> (appears in [Shot 1], [Shot 2]): fully_preserved - The referenced facial identity, dark hairstyle, skin tone, physique and dark shorts remain consistent throughout the shots.

detailed_description:
The target video has a naturalistic live-action style with soft, even indoor lighting and clear exercise movement in a simple room.

[Shot 1] The established frontal view continues as <Subject 1> follows the steady exercise rhythm. [Shot 2] At 00:01.625, the camera cuts to a static medium-wide left-side profile view, with the head toward the left of the frame and the feet toward the right. The entire head, torso, bent knees and planted feet fit comfortably inside the composition. <Subject 1> raises and lowers the torso at the established pace with arms crossed over the chest. The side view clearly shows the shoulders lifting from the mat and returning on each repetition. Soft room tone, breathing, clothing rustles and mat contact accompany the exercise.

The person has the facial features, dark hairstyle, skin tone, physique and dark exercise shorts defined by <Subject 1> in the reference image. The shorts sit naturally at the waist and form small folds around the hips as the torso moves. Soft room light reveals the face, shoulders and abdomen with gentle shading. The dark mat remains flat against the beige floor, with its long edges aligned with the person's body. The pale wall and floor establish a simple exercise-room setting. Each repetition begins with the back approaching the mat, the knees comfortably bent and the soles supported by the mat. The shoulders lift first, followed by the upper back, as the torso rises toward the thighs. The hips remain supported throughout the rise. The crossed forearms move with the chest and stay close to the body. A brief upright phase flows into a controlled descent, with the back and shoulders progressively returning toward the mat. The next repetition follows at the same moderate exercise pace. The head follows the torso naturally, and the gaze follows the direction of the face. The feet retain their planted positions while the upper body performs the exercise. The movement remains active through the closing moment of the shot. An audible exhalation accompanies the effort of each rise. A softer inhalation accompanies the lowering movement. Short fabric rustles follow the motion of the shorts and crossed arms, and gentle padded contact marks the shoulders returning toward the mat. Low indoor room tone supports these close physical sounds throughout the exercise.

overall_soundscape:
Quiet indoor room tone, rhythmic exertion breathing, soft clothing rustles and gentle exercise-mat contact.

non_diegetic_music:
N/A
```
