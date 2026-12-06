/* Anonymous hosted progress lives in the browser. The curriculum payload
   from the server has empty stats for that viewer, so the dashboard hero
   would stay at 0% unless these totals are recomputed here. */

function overlayAnonymousCurriculum(curr, local) {
  if (!curr) return curr;
  const progress = local || { exercises: {}, milestones: {} };
  const exercises = progress.exercises || {};
  const milestones = progress.milestones || {};
  curr.progress = progress;
  const projects = curr.projects || [];
  let exercisesDone = 0;
  let exercisesTotal = 0;
  let milestonesDone = 0;
  let milestonesTotal = 0;
  let projectsCompleted = 0;
  for (const project of projects) {
    const ids = project.exercise_ids || [];
    const done = ids.filter((id) => exercises[id]).length;
    const msDone = (milestones[project.id] || []).length;
    const exTotal = project.exercises_total != null ? project.exercises_total : ids.length;
    const msTotal = project.milestones_total || 0;
    project.exercises_done = done;
    project.milestones_done = msDone;
    exercisesDone += done;
    exercisesTotal += exTotal;
    milestonesDone += msDone;
    milestonesTotal += msTotal;
    if (exTotal > 0 && done >= exTotal && msDone >= msTotal) projectsCompleted += 1;
  }
  const denom = Math.max(1, exercisesTotal + milestonesTotal);
  curr.stats = {
    exercises_done: exercisesDone,
    exercises_total: exercisesTotal,
    milestones_done: milestonesDone,
    milestones_total: milestonesTotal,
    projects_completed: projectsCompleted,
    projects_total: projects.length,
    pct: Math.round((100 * (exercisesDone + milestonesDone)) / denom),
  };
  return curr;
}

function resumeExerciseTitle(project, exerciseId) {
  if (!project || !exerciseId) return null;
  const fromList = (project.exercises || []).find((ex) => ex && ex.id === exerciseId);
  if (fromList && fromList.title) return fromList.title;
  const titles = project.exercise_titles || {};
  return titles[exerciseId] || exerciseId;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { overlayAnonymousCurriculum, resumeExerciseTitle };
}
