<script>
    import { formDraft } from '../lib/formDraft.svelte.js';
    import { post } from '../lib/api.svelte';

    import UserSelector from './autocomplete/UserSelector.svelte';

    let { batch_id, onSave = defaultOnSave } = $props();

    let data = $state({
        id: '',
        batch: batch_id,
        title: '',
        description: '',
        responsible_person: ''
    });
    let disabled = false; // TODO
    let error = $state('');
    let saving = $state(false);

    const draft = formDraft(['technique', batch_id], {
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
        const resp = await post(`batch/${encodeURIComponent(batch_id)}/experiments`,data);
        if (resp.ok) {
            const saved = await resp.json();
            await draft.clear();
            onSave(saved);
        }
        // TODO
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

<h2>Add Technique</h2>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
    <label>Experiment</label>
    <span>{batch_id}</span>

    <label>ID</label>
    <input type="text" bind:value={data.id} required/>

    <label>Title</label>
    <input type="text" bind:value={data.title} required/>

    <label>Description</label>
    <textarea bind:value={data.description}></textarea>

    <label>Responsible person</label>
    <UserSelector {commit}/>

    <span/>
    <button type="submit" {disabled}>{saving ? 'Saving…' : 'Save technique'}</button>
</form>
{#if error}
<p role="alert">{error}</p>
{/if}
