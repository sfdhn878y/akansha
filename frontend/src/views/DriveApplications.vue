<template>
  <div class="box">
    <h2>Received Applications</h2>

    <ul>
      <li v-for="app in applications" :key="app.id">
        {{ app.student_name }}
        <button @click="review(app.id)">review application</button>
      </li>
    </ul>
  </div>
</template>

<script>
import axios from "axios";

export default {
  data() {
    return { applications: [] };
  },
  mounted() {
    axios
      .get(
        "http://127.0.0.1:5001/admin/applications",
        {
          headers: {
            Authorization: "Bearer " + localStorage.getItem("token")
          }
        }
      )
      .then(res => {
        this.applications = res.data;
      });
  },
  methods: {
    review(id) {
      this.$router.push(`/application/${id}`);
    }
  }
};
</script>