<script>
    // TODO: Extend to allow for multiple models

    import { get } from '../lib/api.svelte';
    import UserSelector from "./autocomplete/UserSelector.svelte";
    let { button = "Save", model_name, onSave = defaultOnSave, template = {}, title = null } = $props();
    let fields = $state(null);
    let data = $state(template);

    function defaultOnSave(json){
        console.log('Form Input:', json);
    }

    function typeOf(field){
        if (field.type === 'str') return 'text';
        if (field.type === 'datetime') return 'datetime-local';
        console.warn('unknown type:', field.type, 'Please add corresponding type to function typeOf in AutoForm.svelte!');
        return 'text';
    }

    async function loadModel(){
        fields = false;
        const resp = await get(`model/${model_name}`);
        if (resp.ok) {
            let json = await resp.json();
            for (let field of json) {
                if (!data[field.name]) data[field.name] = null;
            }
            fields = json;
        }
    }

    function onsubmit(ev){
        ev.preventDefault();
        ev.stopPropagation();
        onSave(data);
    }

    $effect(loadModel);
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 0.5rem;
    }
    label{
        display: block;
        text-align: left;
        text-transform: capitalize;
    }
</style>

{#if title}
<h2>{title}</h2>
{/if}
{#if fields}
<form {onsubmit}>
    {#each fields.filter(f => f.form !== 'hidden') as field}
    {#if field.form === "fixed"}
    <span>{data[field.name]}</span>
    {:else if field.type === 'UserId' && field.name != 'id'} <!-- when field.name is id and type is UserId, we are in the user form -->
    <UserSelector bind:user_id={data[field.name]}/>
    {:else if field.name === 'description'}
    <textarea bind:value={data[field.name]} />
    {:else}
    <input type={typeOf(field)} bind:value={data[field.name]} />
    {/if}
    <label>{field.name.replace('_', ' ')}{field.optional||field.form=== "fixed"?'':'*'}</label>
    {/each}
    <button type="submit">{button}</button>
</form>
{/if}

<pre>
    <code>
        {JSON.stringify({fields,data}, null, 2)}
    </code>
</pre>
<!-- -->