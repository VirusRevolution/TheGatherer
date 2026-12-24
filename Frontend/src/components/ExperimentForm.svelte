<script>
    import { formDraft } from '../lib/formDraft.svelte.js';
    import { post, put } from '../lib/api.svelte';

    import UserSelector from './autocomplete/UserSelector.svelte';

    let { batch_id, technique = null, onSave = defaultOnSave } = $props();

    let data = $state({
        id: technique?.id ?? '',
        batch: batch_id,
        title: technique?.title ?? '',
        description: technique?.description ?? '',
        responsible_person: technique?.responsible_person ?? ''
    });
    let error = $state('');

    const draft = formDraft(technique ? ['technique', batch_id, technique.id] : ['technique', batch_id], {
        capture: () => data.responsible_person,
        restore: person => { data.responsible_person = person; }
    });

    function commit(user) {
        data.responsible_person = user.id;
    }

    function defaultOnSave(experiment){
		console.log('saved',experiment);
	}

    async function onsubmit(ev) {
        ev.preventDefault();
        error = '';
        const endpoint = `batch/${encodeURIComponent(batch_id)}/experiments`;
        try {
            const resp = technique ? await put(`${endpoint}/${encodeURIComponent(technique.id)}`, data) : await post(endpoint, data);
            const saved = await resp.json();
            if (!resp.ok) throw new Error(typeof saved.detail === 'string' ? saved.detail : 'Could not save technique.');
            await draft.clear();
            onSave(saved);
        } catch (cause) {
            error = cause.message;
        }
    }
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
    }
    label{
        display: block;
    }
</style>

<h2>{technique ? 'Edit Technique' : 'Add Technique'}</h2>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
    <label>Experiment</label>
    <span>{batch_id}</span>

    <label>ID</label>
    <input type="text" bind:value={data.id} readonly={!!technique} required/>

    <label>Title</label>
    <input type="text" bind:value={data.title} required/>

    <label>Description</label>
    <textarea bind:value={data.description}></textarea>

    <label>Responsible person</label>
    <UserSelector {commit} preset={technique?.responsible_person ?? ''} />

    <span/>
    <button type="submit" disabled={draft.busy}>Save technique</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
