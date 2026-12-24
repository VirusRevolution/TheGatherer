<script>
	import { formDraft } from '../../lib/formDraft.svelte.js';
	import { setup_fields } from './fields.svelte';
	import { post }   from '../../lib/api.svelte';

	let { experiment, onSave } = $props();

	let data = $state({ experiment_id: experiment.id });
	let disabled = false; // TODO
	let error = $state('');
	let saving = $state(false);

	function commit(user) {
		data.general.responsible_person = user.id;
	}

	const draft = formDraft(['nanoparticle', experiment.batch, experiment.id]);

	async function onsubmit(ev) {
		ev.preventDefault();
		const resp = await post('nanoparticle',data);
		if (resp.ok) {
			const setup = await resp.json();
			await draft.clear();
			onSave(setup);
		}
		// TODO: handle errors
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

<h2>Add Nanoparticle Tracking Experiment</h2>
<p>{experiment.id}: {experiment.title}</p>
<p>{experiment.description}</p>

<h3>Sample Preparation</h3>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	{#each setup_fields as field}
	<label>{field.replace(/_/g, ' ')}</label>
	<input type="text" bind:value={data[field]} />
	{/each}

	<span></span>
	<button type="submit" {disabled}>{saving ? 'Saving…' : 'Save tracking record'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}

<pre>
	<code>
		{JSON.stringify(data, null, 2)}
	</code>
</pre>