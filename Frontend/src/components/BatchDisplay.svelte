<script>
	import Aliquots from './Aliquots.svelte';
	import UserDisplay from './UserDisplay.svelte';
	let { batch } = $props();
</script>

<h1>Batch {batch.id}</h1>

<table>
	<tbody>
		<tr>
			<th>ID</th>
			<td>{batch.id}</td>
		</tr>
		<tr>
			<th>Virus</th>
			<td>{batch.virus}</td>
		</tr>
		<tr>
			<th>Responsible person</th>
			<td>
				<UserDisplay id={batch.responsible_person} />
			</td>
		</tr>
	</tbody>
</table>

<Aliquots {batch} />
