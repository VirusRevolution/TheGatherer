<script>
	import { onMount } from 'svelte';
	import { user } from '../lib/user.svelte';
	import InfectionBatchForm from './InfectionBatchForm.svelte';
	import { get } from '../lib/api.svelte';
	import InfectionExperimentDisplay from './InfectionExperimentDisplay.svelte';
	import InfectionExperimentForm from './InfectionExperimentForm.svelte';
	import Overlay from './Overlay.svelte';
	import UserDisplay from './UserDisplay.svelte';

	let { batch } = $props();
	let experiments = $state([]);
	let infectionBatches = $state([]);
	let form = $state(null);
	let selected = $state(null);
	let loading = $state(true);
	let message = $state('');

	function belongsToBatch(experiment) {
		return experiment.batches.some(infectionBatch => infectionBatch.batch_id === batch.id);
	}

	async function loadExperiments() {
		try {
			const batchesResponse = await get(`infection/batches/${encodeURIComponent(batch.id)}`);
			if (!batchesResponse.ok) throw new Error();
			infectionBatches = await batchesResponse.json();
			const response = await get('infection');
			if (!response.ok) throw new Error();
			experiments = (await response.json()).filter(belongsToBatch);
		} catch {
			message = 'Could not load infection batches or experiments.';
		} finally {
			loading = false;
		}
	}

	function onBatchSave(infectionBatch) {
		infectionBatches.push(infectionBatch);
 	form = null;
	}

	function onSave(experiment) {
		form = null;
		message = '';
		if (belongsToBatch(experiment)) experiments.push(experiment);
		else message = 'Experiment saved under a different or unassigned batch.';
	}

	onMount(loadExperiments);
</script>

<h2>Infection experiments</h2>
{#if form === 'batch'}
	<Overlay on_close={() => form = null}>
		<InfectionBatchForm {batch} onSave={onBatchSave} />
	</Overlay>
{:else if form === 'experiment'}
	<Overlay on_close={() => form = null}>
		<InfectionExperimentForm {batch} {infectionBatches} {onSave} />
	</Overlay>
{:else}
	{#if user.is_admin}
		<button disabled={loading} onclick={() => form = 'batch'}>Add infection batch</button>
	{/if}
	<button disabled={loading || !infectionBatches.length} onclick={() => form = 'experiment'}>Add infection experiment</button>
	{#if !loading && !infectionBatches.length && !message}<p>Create an infection batch first.</p>{/if}
{/if}
{#if message}<p role="status">{message}</p>{/if}
<table>
	<thead><tr><th>ID</th><th>Title</th><th>Responsible person</th><th>Date</th></tr></thead>
	<tbody>
		{#each experiments as experiment (experiment.general.id)}
			<tr>
				<td><button onclick={() => selected = experiment}>{experiment.general.id}</button></td>
				<td>{experiment.general.title}</td>
				<td><UserDisplay id={experiment.general.responsible_person} /></td>
				<td>{experiment.general.date.replace('T', ' ')}</td>
			</tr>
		{/each}
	</tbody>
</table>

{#if selected}
	<Overlay on_close={() => selected = null}>
		<InfectionExperimentDisplay experiment={selected} />
	</Overlay>
{/if}