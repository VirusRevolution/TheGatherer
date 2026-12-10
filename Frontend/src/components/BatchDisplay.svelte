<script>
	import Aliquots from './Aliquots.svelte';
	import InfectionExperiments from './InfectionExperiments.svelte';
	import UserDisplay from './UserDisplay.svelte';
	let { batch } = $props();
	let showInfections = $state(false);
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

<button aria-pressed={!showInfections} onclick={() => showInfections = false}>Aliquots</button>
<button aria-pressed={showInfections} onclick={() => showInfections = true}>Infection experiments</button>

{#if showInfections}
	<InfectionExperiments {batch} />
{:else}
	<Aliquots {batch} />
{/if}
