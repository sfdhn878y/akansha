<p>Name: {{ student.name }}</p>
<p>Department: {{ student.department }}</p>

<button @click="status='Shortlist'">Shortlist</button>
<button @click="status='Reject'">Reject</button>

<button @click="saveStatus">Save</button>