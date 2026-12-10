<script>
	import UserDisplay from './UserDisplay.svelte';
	let { experiment } = $props();
</script>

<h1>{experiment.general.title}</h1>
<table>
	<tbody>
		<tr><th>ID</th><td>{experiment.general.id}</td></tr>
		<tr><th>Description</th><td>{experiment.general.description}</td></tr>
		<tr><th>Responsible person</th><td><UserDisplay id={experiment.general.responsible_person} /></td></tr>
		<tr><th>Date</th><td>{experiment.general.date.replace('T', ' ')}</td></tr>
	</tbody>
</table>
<h2>Samples</h2>
<table>
	<thead><tr><th>Sample code</th><th>Infection batch</th><th>Virus</th></tr></thead>
	<tbody>
		{#each experiment.samples as sample}
			<tr><td>{sample.sample_code}</td><td>{sample.batch_id}</td><td>{sample.virus_name}</td></tr>
		{/each}
	</tbody>
</table>
{#if experiment.sample_files.length}
	<h2>Files</h2>
	<ul>{#each experiment.sample_files as file}<li>{file.file_name}</li>{/each}</ul>
{/if}