<template>
  <div style="padding:40px; color:white; background:#0f172a; min-height:100vh;">
    <h1>Schedule Interview</h1>
    <p style="color:#64748b; margin-top:8px;">Coming soon — interview scheduling for application #{{ $route.params.appId }}.</p>
    <button @click="$router.back()" style="margin-top:20px; padding:8px 16px; cursor:pointer;">
      Go Back
    </button>
  </div>
</template>
<script>
export default { name: "ScheduleInterview" }
</script>