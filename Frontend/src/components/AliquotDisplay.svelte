<script>
	import BatchDisplay   from './BatchDisplay.svelte';
	import InfectionExperiments from './InfectionExperiments.svelte';
	import UserDisplay    from './UserDisplay.svelte';

	let { aliquot, batch } = $props();

</script>

<h1>Aliquot {aliquot.id}</h1>

<table>
	<tbody>
		<tr>
			<th>ID</th>
			<td>{aliquot.id}</td>
		</tr>
		<tr>
			<th>Batch</th>
			<td>{aliquot.batch_id}</td>
		</tr>
		<tr>
			<th>Responsible person</th>
			<td>
				<UserDisplay id={aliquot.responsible_person} />
			</td>
		</tr>
	</tbody>
</table>

<InfectionExperiments {batch} {aliquot} />