<template>
  <div class="box">
    <h2>Student Application</h2>

    <p><b>Name:</b> {{ data.student_name }}</p>
    <p><b>Department:</b> {{ data.department }}</p>
    <p><b>Skills:</b> {{ data.skills }}</p>

    <a :href="data.resume" target="_blank">view resume</a>

    <select>
      <option>Shortlist</option>
      <option>Waitlist</option>
      <option>Reject</option>
    </select>

    <button @click="$router.back()">Back</button>
  </div>
</template>

<script>
import axios from "axios";

export default {
  data() {
    return { data: {} };
  },
  mounted() {
    axios
      .get(
        `http://127.0.0.1:5001/admin/application/${this.$route.params.appId}`,
        {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("token")
          }
        }
      )
      .then(res => {
        this.data = res.data;
      });
  }
};
</script>