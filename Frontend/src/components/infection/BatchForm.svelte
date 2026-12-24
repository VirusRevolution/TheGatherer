<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import { post } from '../../lib/api.svelte';

	let { batch_id, onSave } = $props();
	let saving = $state(false);
	let error = $state('');

	const fields = [
		['batch_number', 'Batch Number'],
		['batch_prep_date', 'Preparation date', 'date'],
		['cell_culture_passage', 'Cell culture passage'],
		['material_type', 'Material type'],
		['material_volume', 'Material volume', 'number', '1', 'mL'],
		['physical_state', 'Physical state'],
		['reconstitution_method', 'Reconstitution method'],
		['culture_medium', 'Culture medium'],
		['antibiotics', 'Antibiotics'],
		['titer', 'Titer', 'number', 'any'],
		['storage_spec', 'Storage specification'],
		['contamination', 'Contamination'],
		['treatment', 'Treatment'],
		['identity_methods', 'Identity methods'],
		['notes', 'Notes'],
	];

	const draft = formDraft(['infection-details', batch_id]);

	async function saveBatch(event) {
		event.preventDefault();
		if (saving) return;
		const data = Object.fromEntries([...new FormData(event.currentTarget)].filter(([, value]) => value !== ''));
		data.batch_id = batch_id;
		saving = true;
		error = '';
		try {
			const response = await post(`infection/batch/${encodeURIComponent(batch_id)}`, data);
			if (!response.ok) throw new Error(`Could not save infection batch (${response.status}).`);
			const details = await response.json();
			await draft.clear();
			onSave(details);
		} catch (cause) {
			error = cause.message;
		} finally {
			saving = false;
		}
	}
</script>

<style>
	form {
		display: grid;
		grid-template-columns: 1fr 1fr 1fr;
		gap: 0.5rem;
		max-height: 65vh;
		overflow-y: auto;
	}
	form>*:nth-child(3n-2){
		text-align: right;
	}
	form>*:nth-child(3n){
		text-align: left;
	}
</style>

<h2>Add infection details</h2>
<form use:draft.attach onsubmit={draft.submit(saveBatch)}>
	<span>Experiment</span>
	<span>{batch_id}</span>
	<span></span>
	{#each fields as [name, label, type, step, unit] (name)}
		<label for={name}>{label}</label>
		<input id={name} {name} type={type ?? 'text'} {step} />
		<span>{unit}</span>
	{/each}
	<span></span><button disabled={saving}>Save infection details</button>
	{#if error}<p class="warn" role="alert">{error}</p>{/if}
</form>

