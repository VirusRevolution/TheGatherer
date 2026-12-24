<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import { post }    from '../../lib/api.svelte';
	import DraftActions from '../DraftActions.svelte';
	import UserDisplay from '../../UserDisplay.svelte';

	let { experiment, batch_id, aliquot, onSampleSave } = $props();
	let saving = $state(false);
	let error = $state('');
	const fields = [
		'sample_code', 'virus_name', 'virus_strain', 'virus_species', 'virus_genus',
		'virus_family', 'virus_order', 'host_name', 'propagation_type',
		'propagation_substrate', 'propagation_incubation', 'propagation_expected_effect',
		'providing_institution', 'providing_date', 'reference_doi', 'notes',
	];

	const draft = formDraft(['legacy-infection-sample', batch_id, experiment.general.id, aliquot.id]);

	async function saveSample(event) {
		event.preventDefault();
		if (saving) return;
		const form = event.currentTarget;
		const experimentId = experiment.general.id;
		const details = Object.fromEntries([...new FormData(form)].filter(([, value]) => value !== ''));
		saving = true;
		error = '';
		try {
			const response = await post(`infection/${encodeURIComponent(experimentId)}/samples`, {
				...details, batch_id: batch_id, aliquot_id: aliquot.id,
			});
			if (!response.ok) throw new Error(`Could not save sample (${response.status}).`);
			const sample = await response.json();
			await draft.clear();
			onSampleSave(experimentId, sample);
			form.reset();
		} catch (cause) {
			error = cause.message;
		} finally {
			saving = false;
		}
	}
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
<h2>Add sample</h2>
<form use:draft.attach onsubmit={draft.submit(saveSample)}>
	{#each fields as field (field)}
		<label for={`sample-${field}`}>{field.replaceAll('_', ' ')}</label>
		{#if field === 'notes'}
			<textarea id={`sample-${field}`} name={field}></textarea>
		{:else}
			<input id={`sample-${field}`} name={field}
				type={field === 'providing_date' ? 'datetime-local' : 'text'}
				value=""
				maxlength={255} required={field === 'sample_code' || field === 'virus_name'} />
		{/if}
	{/each}
	<span></span><button disabled={saving}>Save sample</button>
	{#if error}<p role="alert">{error}</p>{/if}
</form>
<DraftActions {draft} />

<h2>Samples</h2>
<table>
	<thead><tr><th>Sample code</th><th>Infection batch</th><th>Virus</th></tr></thead>
	<tbody>
		{#each experiment.samples.filter(sample => sample.aliquot_id === aliquot.id) as sample}
			<tr><td>{sample.sample_code}</td><td>{sample.batch_id}</td><td>{sample.virus_name}</td></tr>
		{/each}
	</tbody>
</table>
{#if experiment.sample_files.length}
	<h2>Files</h2>
	<ul>{#each experiment.sample_files as file}<li>{file.file_name}</li>{/each}</ul>
{/if}

<style>
	form { display: grid; grid-template-columns: 1fr 1fr; max-height: 45vh; overflow: auto; }
</style>