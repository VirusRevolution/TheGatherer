<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import { setup_fields } from './fields.svelte';
	import { post }   from '../../lib/api.svelte';

	let { experiment, existing = null, onSave } = $props();

	let data = $state(existing ? $state.snapshot(existing) : { experiment_id: experiment.id });
	let error = $state('');

	function commit(user) {
		data.general.responsible_person = user.id;
	}

	const draft = formDraft(existing ? ['edit-nanoparticle', experiment.id] : ['nanoparticle', experiment.batch, experiment.id]);

	async function onsubmit(ev) {
		ev.preventDefault();
		error = '';
		try {
			const endpoint = existing ? `nanoparticle/${encodeURIComponent(experiment.id)}` : 'nanoparticle';
			const resp = await post(endpoint, data);
			if (!resp.ok) throw new Error(`Could not save tracking data (${resp.status}).`);
			const setup = existing ? data : await resp.json();
			await draft.clear();
			onSave(setup);
		} catch (cause) {
			error = cause.message;
		}
	}
</script>

<style>
	h3{
		grid-column-end: span 2;
	}
	form{
		display: grid;
		grid-template-columns: 1fr 1fr;
		row-gap: 3px;
	}
	label{
		display: block;
		text-transform: capitalize;
		text-align: right;
		padding: 0 10px 0;
	}
</style>

<h2>{existing ? 'Edit nanoparticle tracking data' : 'Add Nanoparticle Tracking Experiment'}</h2>
<p>{experiment.id}: {experiment.title}</p>
<p>{experiment.description}</p>

<h3>Sample Preparation</h3>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	{#each setup_fields as field}
	<label>{field.replace(/_/g, ' ')}</label>
	<input type="text" bind:value={data[field]} />
	{/each}

	<span></span>
	<button type="submit" disabled={draft.busy}>Save tracking record</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}

<pre>
	<code>
		{JSON.stringify(data, null, 2)}
	</code>
</pre>