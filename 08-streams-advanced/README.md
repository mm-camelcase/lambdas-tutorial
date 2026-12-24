# Advanced Streams 

## The Spliterator pattern

- What Is a Spliterator?
	- The object on which a Stream is built
	
- We can build our own bespoke stream processor using the Spliterator pattern

- Example: We want to construct people object from a text file that looks like this...

```
Alice
52
New York
Brian
25
Chicago
Chelsea
19
London
David
44
Paris
Erica
32
Berlin
Francisco
64
Mexico
```

- The standard file stream will just return 1 line (a `String`) at a time.
	- What if we want to update it to return a person object each iteration...
	
```java
Path path = Paths.get("files/people.txt");
        
try (Stream<String> lines = Files.lines(path);) {
	
	Spliterator<String> lineSpliterator = lines.spliterator();
	Spliterator<Person> peopleSpliterator = new PersonSpliterator(lineSpliterator);
	
	Stream<Person> people = StreamSupport.stream(peopleSpliterator, false);
	people.forEach(System.out::println);
	
} catch (IOException ioe) {
	ioe.printStackTrace();
}
```

- We can grab a Stream, wrap it (i.e. create a Spliterator interface implementation and hold a ref to the original inside),  and change the behaviour to
	- iterate 3 lines at a time
	- return `Person()` objects

```java
public class PersonSpliterator implements Spliterator<Person> {

	private final Spliterator<String> lines;
	private String name;
	private String age;
	private String city;

	public PersonSpliterator(Spliterator<String> lines) {
		this.lines = lines;
	}

	@Override
	public boolean tryAdvance(Consumer<? super Person> action) {
		if (lines.tryAdvance(line -> name = line)
				&& lines.tryAdvance(line -> age = line)
				&& lines.tryAdvance(line -> city = line)) {
			action.accept(new Person(name, Integer.parseInt(age), city));
			return true;
		}
		return false;
	}

	@Override
	public Spliterator<Person> trySplit() {
		return null; // no parallel splitting
	}

	@Override
	public long estimateSize() {
		return lines.estimateSize() / 3;
	}

	@Override
	public int characteristics() {
		return lines.characteristics() & ORDERED;
	}
}
```


## File Concatenation Example

- Using `Stream.of` (`Stream.concat` can only take 2 params)
- `Stream.of` returns a Stream of Streams
- flatMap can unwrap it easily 
	- first case unwrap streams containing 4 other streams
	- second case unwrap stream of strings into words

```java
Stream<String> stream1 = Files.lines(Paths.get("files/TomSawyer_01.txt")) ;
Stream<String> stream2 = Files.lines(Paths.get("files/TomSawyer_02.txt")) ;
Stream<String> stream3 = Files.lines(Paths.get("files/TomSawyer_03.txt")) ;
Stream<String> stream4 = Files.lines(Paths.get("files/TomSawyer_04.txt")) ;

//        System.out.println("Stream 1 : " + stream1.count());
//        System.out.println("Stream 2 : " + stream2.count());
//        System.out.println("Stream 3 : " + stream3.count());
//        System.out.println("Stream 4 : " + stream4.count());


Stream<Stream<String>> streamOfStreams = 
	Stream.of(stream1, stream2, stream3, stream4);

//        System.out.println("# streams: " + streamOfStreams.count());
Stream<String> streamOfLines = 
	streamOfStreams.flatMap(Function.identity());	//NB: Function.identity() is the same as stream -> stream, ie fn that returns passed value

//        System.out.println("# lines " + streamOfLines.count());

Function<String, Stream<String>> lineSplitter = 
		line -> Pattern.compile(" ").splitAsStream(line);

Stream<String> streamOfWords = 
	streamOfLines.flatMap(lineSplitter)
		.map(word -> word.toLowerCase())
		.filter(word -> word.length() == 4)
		.distinct();

System.out.println("# words :" + streamOfWords.count());
```


## Stream State

- Remember a stream doesn't store data
	- but it does have state called 'characteristics' as an encoded bit word
	
```java
Spliterator.ORDERED
Spliterator.SIZED
Spliterator.SUBSIZED
Spliterator.DISTINCT
etc.
```

- It is all about performance!

```java
// HashSet
HashSet<Person> people = ... ;
people.stream()
	.distinct() // a Set source is already DISTINCT, so this step can be skipped
	.sorted(Comparator.comparing(Person::getName)) // not SORTED, so this sorts when forEach runs
	.forEach(System.out::println);
```

## Streams of Numbers

- we would like to compute the average of the ages our list of people

```java
// average of the ages of the people from our list
List<Person> people = ... ;
people.stream()                            
	.map(person -> person.getAge()) // Stream<Integer>
	.filter(age -> age > 20)
	.average();					// does not compile: Stream<T> has no average()
```


- How to convert a Stream<Integer>to an IntStream?

```java
// average of the ages of the people from our list
List<Person> people = ... ;
people.stream()                            // average
	.map(person -> person.getAge()) // Stream<Integer>
	.filter(age -> age > 20)
	.mapToInt(i -> i) // IntStream
	.average();
```

but here `map` boxes each age into an `Integer` and `mapToInt` unboxes it again

```java
// average of the ages of the people from our list
List<Person> people = ... ;
people.stream()                            // average
	.mapToInt(person -> person.getAge()) // IntStream
	.filter(age -> age > 20)
	// .mapToInt(i -> i)
	.average();
```

this avoids the boxing and unboxing


What Is a Stream of Numbers?
- Streams of numbers are there to avoid the cost of boxing / unboxing
- Three types: IntStream, LongStream and DoubleStream
- The patterns to build them are simple:

```java
// build from a varargs
LongStream streamOfLongs = LongStream.of(1L, 2L, 3L);
```

```java
// convert from a Stream<Person>
IntStream streamOfInts = people.stream().mapToInt(Person::getAge);
```

```java
// box a Stream if needed
Stream<Long> boxedStream = LongStream.of(1L, 2L, 3L).boxed();
```

```java
// box a Stream if needed
Stream<Long> boxedStream = LongStream.of(1L, 2L, 3L).mapToObj(l -> l);
```

- Stream of numbers have special methods, not on Stream<T>

```java
// on IntStream (a stream can be used once, so each call needs a new one)
int sum = intStream.sum();
OptionalInt min = intStream.min();
OptionalInt max = intStream.max();
OptionalDouble average = intStream.average();
IntSummaryStatistics stats = intStream.summaryStatistics();
```

- Summary statistics compute sum, min, max, count and average in one pass
